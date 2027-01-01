from shape import *


def early(code, st):
    series = {
        row["ngram"].split("_")[0]: np.array(row["timeseries"])
        .reshape(22, 10)
        .sum(1)[st : st + 16]
        for f in (S / "early").glob(code + "-*.json")
        for row in json.loads(f.read_text())
    }
    idx = []
    I = []
    F = []
    omits = []
    for r in (pairs if code == "books" else forms()).itertuples():
        if r.regular not in series or r.irregular not in series:
            omits.append([r.lemma, "no response for one form"])
            continue
        a = series[r.irregular]
        b = series[r.regular]
        m = a + b
        if (m <= 0).any():
            omits.append([r.lemma, "zero joint frequency in a decade"])
            continue
        idx.append(r.lemma)
        I.append(a / m)
        F.append(m / 10)
    pd.DataFrame(omits, columns=["lemma", "reason"]).to_csv(
        O / f"early-{code}-{st}-omits.csv", index=False
    )
    return np.array(I), np.array(F), idx


def summary(a):
    e = a.iloc[:, 3:].subtract(a.target, axis=0)
    loss = e.pow(2).groupby(a.word).mean()
    n = len(loss)
    w = np.random.default_rng(984).multinomial(n, np.full(n, 1 / n), size=10000)
    out = pd.DataFrame(
        dict(n=n, rmse=np.sqrt(loss.mean()), mae=e.abs().groupby(a.word).mean().mean())
    )
    b = np.sqrt((w @ loss.to_numpy()) / n)
    v = b - b[:, loss.columns.get_loc("6_0.01_speed0.2")][:, None]
    out["lo"], out["hi"] = np.quantile(v, [0.025, 0.975], axis=0)
    return out.sort_values("rmse")


def test():
    r = pd.read_csv(O / "curve-dev.csv").drop(columns=["corpus", "start"])
    summary(r).to_csv(O / "curve-reuse.csv")
    for st in [0, 6]:
        rows = []
        for code in ["books", "gray"]:
            I, F, names = early(code, st)
            if len(I) < 5:
                continue
            t = apply(I, F, names)
            t["selective"] = combined(I[:, :10])[0]
            a = pd.concat([t, proposals(I[:, :10], F[:, :10])], axis=1)
            rows.append(a)
        out = pd.concat(rows, ignore_index=True)
        assert out.word.is_unique
        s = summary(out)
        s.to_csv(O / f"early-{st}-scores.csv")
        out.to_csv(O / f"early-{st}-preds.csv", index=False)
        print(
            st,
            s.head(4).round(5).to_string(),
            s.loc[
                [
                    "6_0.01_speed0.2",
                    "6_0.01_plain",
                    "6_0.001_cap",
                    "logit",
                    "mean",
                    "last",
                    "selective",
                    "GB",
                    "ridge10",
                    "block",
                ]
            ]
            .round(5)
            .to_string(),
            flush=True,
        )


if __name__ == "__main__":
    test()
