from gray import *


def combined(V):
    p = physical(V)
    raw = p["0.001/5/plain/1.0/instant"].to_numpy()
    slow = p["0.001/5/slowdown/1.0/instant"].to_numpy()
    history = V[:, -5:]
    swing = np.ptp(history, axis=1)
    total = np.abs(np.diff(history, axis=1)).sum(1)
    net = abs(history[:, -1] - history[:, 0])
    w = np.clip((swing - 0.2) / 0.2, 0, 1) * net / np.maximum(total, 1e-10)
    return (1 - w) * raw + w * slow, w


def fictiondata(code):
    paths = list((S / "fiction").glob(code + "-*.json"))
    assert len(paths) == len(list((S / code).glob("US*.json")))
    series = {
        a["ngram"].split("_")[0]: np.asarray(a["timeseries"]).reshape(19, 10).sum(1)
        for f in paths
        for a in json.loads(f.read_text())
    }
    idx = []
    V = []
    F = []
    table = pairs if code == "books" else forms()
    for row in table.itertuples():
        if row.regular not in series or row.irregular not in series:
            continue
        m = series[row.regular] + series[row.irregular]
        if np.any(m <= 0):
            continue
        idx.append(row.lemma)
        V.append(series[row.irregular] / m)
        F.append(m / 10)
    return np.array(V), np.array(F), idx


def evaluate(corpora):
    rows = []
    scores = []
    for corpus in corpora:
        for code in ["books", "gray"]:
            if corpus == "fiction":
                I, F, names = fictiondata(code)
            elif code == "books":
                I, F, names = bookdata(corpus)
            else:
                I, F, names = books(corpus)
            for st in [0, 3]:
                if corpus == "fiction":
                    t = apply(I[:, st:], F[:, st:], names)
                else:
                    k = "old" if code == "books" else "new"
                    t = pd.read_csv(O / f"{k}-{corpus}-{1930 + st * 10}.csv")
                    assert list(t.word) == names
                t["selective"], weight = combined(I[:, st : st + 10])
                rows.append(t)
                s = stats(t)
                s["source"] = corpus
                s["code"] = code
                s["start"] = 1930 + st * 10
                scores.append(s)
                t.assign(weight=weight).to_csv(
                    O / f"mix-{code}-{corpus}-{1930 + st * 10}.csv", index=False
                )
    lab = "fiction" if "fiction" in corpora else "reuse"
    pool = pd.concat(rows, ignore_index=True)
    e = pool.iloc[:, 3:].subtract(pool.target, axis=0)
    mse = e.pow(2).groupby(pool.word).mean()
    w = np.random.default_rng(2266).multinomial(
        len(mse), np.full(len(mse), 1 / len(mse)), size=10000
    )
    b = np.sqrt((w @ mse.to_numpy()) / len(mse))
    g = b - b[:, mse.columns.get_loc("selective")][:, None]
    r = pd.DataFrame(
        dict(
            rmse=mse.mean() ** 0.5,
            mae=e.abs().groupby(pool.word).mean().mean(),
            n=len(mse),
        )
    )
    r["lo"], r["hi"] = np.quantile(g, [0.025, 0.975], axis=0)
    r.sort_values("rmse", inplace=True)
    r.to_csv(O / f"{lab}-combined.csv")
    pd.concat(scores).to_csv(O / f"{lab}-details.csv")
    print(
        lab,
        r.head(6).round(5).to_string(),
        r.loc["selective"].round(4).to_dict(),
        flush=True,
    )


if __name__ == "__main__":
    evaluate(["US", "GB"])
    evaluate(["fiction"])
