from newions import *


def groups5(d, seed):
    ions = np.unique(np.r_[d.A, d.B])
    lookup = {
        x: k % 5 for k, x in enumerate(np.random.default_rng(seed).permutation(ions))
    }
    a = d.A.map(lookup).to_numpy()
    b = d.B.map(lookup).to_numpy()
    for m, n in combinations_with_replacement(range(5), 2):
        i = np.where(~np.isin(a, [m, n]) & ~np.isin(b, [m, n]))[0]
        j = np.where((np.minimum(a, b) == m) & (np.maximum(a, b) == n))[0]
        assert not set(np.r_[d.A[i], d.B[i]]) & set(np.r_[d.A[j], d.B[j]])
        if len(j):
            yield i, j


def evaluate():
    d = read()
    y = d.y.to_numpy()
    M = inputs(d)
    rows = []
    preds = []
    for seed in range(925, 931):
        t = d[["formula", "A", "B", "X", "y"]].copy()
        n = np.zeros(len(d))
        scores = {}
        for k, (i, j) in enumerate(groups5(d, seed)):
            n[j] += 1
            t.loc[j, "fold"] = k
            t.loc[j, "ntrain"] = len(i)
            x = M["plus"]
            b = bank()
            v = run({k: b[k] for k in ["Extra", "GB", "XGB2"]}, x[i], x[j], y[i])
            x = M["id"]
            v["idGB"] = run({"GB": b["GB"]}, x[i], x[j], y[i])["GB"]
            v["geo"] = 0.5 * (v["GB"] + v["Extra"])
            v["tau"] = d.margin.to_numpy()[j]
            w = np.where(np.isin(d.x.to_numpy()[j], d.x.to_numpy()[i]), 1 / 3, 0.8)
            v["old"] = (1 - w) * v["geo"] + w * np.tanh(3 * v["tau"])
            v["vote"] = 0.5 * (v["geo"] + np.tanh(2 * v["tau"]))
            v["voteID"] = 0.5 * (v["idGB"] + np.tanh(2 * v["tau"]))
            v["rank"] = 0.5 * (v["Extra"] + np.tanh(2 * v["tau"]))
            for key, s in v.items():
                scores.setdefault(key, np.zeros(len(d)))[j] = s
        assert (n == 1).all()
        t = t.assign(**scores)
        t.to_csv(Q / f"ions-{seed}.csv", index=False)
        preds.append(t)
        for key, s in scores.items():
            rows.append([seed, key, *stats(y, s)])
        rep = pd.DataFrame(
            rows, columns="seed name correct acc tpr tnr bal auc".split()
        )
        rep.to_csv(Q / "ions-repeats.csv", index=False)
        print(
            seed,
            rep[rep.seed == seed]
            .sort_values("bal", ascending=False)
            .head(3)
            .round(5)
            .to_string(index=False),
            flush=True,
        )
    summary = (
        rep.drop(columns="seed")
        .groupby("name")
        .mean()
        .sort_values("bal", ascending=False)
    )
    summary.to_csv(Q / "ions-summary.csv")
    rng = np.random.default_rng(531)
    rows = []
    for col in ["A", "B"]:
        ids = np.unique(d[col], return_inverse=True)[1]
        L = ids.max() + 1
        W = rng.multinomial(L, np.full(L, 1 / L), size=10000)
        for key in scores:
            outcomes = np.mean(
                [
                    ((t[key].to_numpy() >= 0) == (y > 0)).astype(float)
                    - ((t.tau.to_numpy() >= 0) == (y > 0)).astype(float)
                    for t in preds
                ],
                axis=0,
            )
            b = np.zeros(len(W))
            for mask in [y > 0, y < 0]:
                b += (
                    0.5
                    * (W @ np.bincount(ids, weights=outcomes * mask))
                    / (W @ np.bincount(ids, weights=mask))
                )
            rows.append(
                [
                    col,
                    key,
                    summary.loc[key, "bal"] - summary.loc["tau", "bal"],
                    *np.nanquantile(b, [0.025, 0.975]),
                ]
            )
    pd.DataFrame(rows, columns="group model delta lo hi".split()).to_csv(
        Q / "ions-ci.csv", index=False
    )


if __name__ == "__main__":
    evaluate()
