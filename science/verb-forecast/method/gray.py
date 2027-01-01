from slowdown import *
from gray_fetch import forms


def books(region):
    raw = {}
    for path in (S / "gray").glob(region + "*.json"):
        for r in json.loads(path.read_text()):
            raw[r["ngram"].split("_")[0]] = (
                np.array(r["timeseries"]).reshape(19, 10).sum(1)
            )
    names = []
    V = []
    F = []
    omit = []
    w = forms()
    assert len(list((S / "gray").glob(region + "*.json"))) == (len(w) + 4) // 5
    for row in w.itertuples():
        if row.regular not in raw or row.irregular not in raw:
            omit.append([row.lemma, "missing"])
            continue
        r = raw[row.regular]
        u = raw[row.irregular]
        if np.min(r + u) <= 0:
            omit.append([row.lemma, "no decade"])
            continue
        names.append(row.lemma)
        V.append(u / (r + u))
        F.append((r + u) / 10)
    pd.DataFrame(omit, columns=["word", "cause"]).to_csv(
        O / f"{region}-omitted.csv", index=False
    )
    return np.array(V), np.array(F), names


def apply(V, F, names):
    t = roll(V, F, names)
    versions = physical(V[:, :10])
    for k, c in {
        "slow": "0.001/5/slowdown/1.0/instant",
        "noSlow": "0.001/5/plain/1.0/instant",
        "lastGate": "0.001/5/direction/1.0/instant",
        "simpleLogit": "0.001/3/plain/0.7/instant",
    }.items():
        t[k] = versions[c]
    t.insert(1, "prior", V[:, :10].mean(1))
    return t


def stats(t):
    e = t.iloc[:, 3:].subtract(t.target, axis=0)
    return pd.DataFrame(
        dict(
            mse=e.pow(2).mean(),
            rmse=e.pow(2).mean() ** 0.5,
            mae=e.abs().mean(),
            n=len(t),
        )
    )


def pooled(table):
    use = table.iloc[:, 3:].subtract(table.target, axis=0)
    mse = use.pow(2).groupby(table.word).mean()
    mae = use.abs().groupby(table.word).mean()
    n = len(mse)
    if n == 0:
        return pd.DataFrame()
    w = np.random.default_rng(398).multinomial(n, np.full(n, 1 / n), size=10000)
    r = pd.DataFrame(dict(rmse=np.sqrt(mse.mean()), mae=mae.mean(), n=n))
    b = np.sqrt((w @ mse.to_numpy()) / n)
    v = b - b[:, mse.columns.get_loc("slow")][:, None]
    r["lo"], r["hi"] = np.quantile(v, [0.025, 0.975], axis=0)
    return r.sort_values("rmse")


def main():
    old = set(pd.read_csv(O / "COHA-1930.csv").word) | set(
        pd.read_csv(O / "dictionary.csv").word
    )
    for case in ["old", "new"]:
        scores = []
        tables = []
        for country in ["US", "GB"]:
            I, F, names = bookdata(country) if case == "old" else books(country)
            for st in [0, 3]:
                t = apply(I[:, st:], F[:, st:], names)
                t.to_csv(O / f"{case}-{country}-{1930 + st * 10}.csv", index=False)
                s = stats(t)
                s["start"] = 1930 + st * 10
                s["corpus"] = country
                scores.append(s)
                tables.append(t)
        score = pd.concat(scores)
        score.to_csv(O / f"{case}-books-bygroup.csv")
        allrows = pd.concat(tables, ignore_index=True)
        for title, mask in [
            ("all", allrows.word.notna()),
            ("variable", allrows.prior.between(0.01, 0.99)),
            ("unseen", ~allrows.word.isin(old)),
        ]:
            q = pooled(allrows[mask])
            q.to_csv(O / f"{case}-books-{title}.csv")
            if len(q):
                print(case, title, q.head(4).round(5).to_string(), flush=True)
                print(
                    q.loc[["slow", "simpleLogit", "GB", "last", "noSlow"]]
                    .round(5)
                    .to_string(),
                    flush=True,
                )


if __name__ == "__main__":
    main()
