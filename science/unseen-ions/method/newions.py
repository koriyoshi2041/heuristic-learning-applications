from contender import *
from itertools import combinations_with_replacement


def inputs(d):
    en = pd.read_csv(S / "electronegativities.csv", header=None).set_index(0)[1]
    e = np.column_stack([d[k].map(en).fillna(0) for k in ["A", "B", "X"]])
    return dict(
        base=base(d),
        plus=extra(d),
        id=np.column_stack(
            [extra(d), e, pd.get_dummies(d[["A", "B", "X"]]).to_numpy(float)]
        ),
    )


def split(d, seed):
    ions = np.unique(np.r_[d.A, d.B])
    p = {
        el: i % 4 for i, el in enumerate(np.random.default_rng(seed).permutation(ions))
    }
    a = d.A.map(p).to_numpy()
    b = d.B.map(p).to_numpy()
    for m, n in combinations_with_replacement(range(4), 2):
        i = np.where(~np.isin(a, [m, n]) & ~np.isin(b, [m, n]))[0]
        j = np.where((np.minimum(a, b) == m) & (np.maximum(a, b) == n))[0]
        assert not set(np.r_[d.A[i], d.B[i]]) & set(np.r_[d.A[j], d.B[j]])
        if len(j):
            yield i, j


def evaluate():
    d = read()
    y = d.y.to_numpy()
    M = inputs(d)
    allrows = []
    for seed in [921, 922, 923, 924]:
        pred = d[["formula", "A", "B", "X", "y"]].copy()
        n = np.zeros(len(d))
        values = {}
        for k, (i, j) in enumerate(split(d, seed)):
            n[j] += 1
            pred.loc[j, "fold"] = k
            pred.loc[j, "ntrain"] = len(i)
            out = {"tau": np.tanh(3 * d.margin.to_numpy()[j])}
            for variant, x in M.items():
                models = bank()
                select = (
                    ["GB", "Extra", "SVM1", "XGB2"]
                    if variant != "plus"
                    else ["GB", "Extra", "SVM1", "XGB2", "RF"]
                )
                m = run({k: models[k] for k in select}, x[i], x[j], y[i])
                for k, s in m.items():
                    out[variant + "_" + k] = s
            out["geo_mean"] = 0.5 * (out["plus_GB"] + out["plus_Extra"])
            w = np.where(np.isin(d.x.to_numpy()[j], d.x.to_numpy()[i]), 1 / 3, 0.8)
            for name, key in [("geo_vote", "geo_mean"), ("id_vote", "id_GB")]:
                out[name] = (1 - w) * out[key] + w * out["tau"]
            for name, q in out.items():
                values.setdefault(name, np.zeros(len(d)))[j] = q
        assert (n == 1).all()
        pred = pred.assign(**values)
        pred.to_csv(Q / f"both-{seed}.csv", index=False)
        for name, s in values.items():
            allrows.append([seed, name, *stats(y, s)])
        results = pd.DataFrame(
            allrows, columns="seed name correct acc tpr tnr bal auc".split()
        )
        results.to_csv(Q / "both-repeats.csv", index=False)
        report = results.groupby("name").mean().sort_values("bal", ascending=False)
        report.to_csv(Q / "both-summary.csv")
        print(seed, report.head(4).round(5).to_string(), flush=True)


if __name__ == "__main__":
    evaluate()
