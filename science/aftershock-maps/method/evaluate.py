"""Run after depth.py. See 方案.md, where the information available in each task is listed."""

from depth import *
import time
from scipy.special import logit


def effectiveness(y, score):
    k = len(y) // 10
    t = np.partition(score, -k)[-k]
    hi = score > t
    tie = score == t
    return ((y & hi).sum() + (k - hi.sum()) * (y & tie).sum() / tie.sum()) / y.sum()


def read_test():
    names = split("Testing")
    with h5py.File(D / "Testing.h5") as f:
        X = np.stack([f[c][:] for c in cols], axis=1)
        Y = f["aftershocksyn"][:] > 0
    return names, X, Y


def run():
    ds = development()
    C = np.mean([u[-1] for u in ds.values()], axis=0)
    profiles = []
    for deep in [False, True]:
        profile = np.mean([u[-1] for u in ds.values() if (u[2] >= 4.5) == deep], axis=0)
        profiles.append(posterior(profile, 0)[0])
    all_p = posterior(C, 0)[0]
    bit = posterior(C, 4)
    full = posterior(C, 10)
    np.savetxt(
        "tables.csv",
        np.stack([all_p, *profiles, bit[0], bit[4], *full]),
        delimiter=",",
        fmt="%.10g",
    )
    names, X, Y = read_test()
    started = time.perf_counter()
    neural = network(X)
    print("network seconds", time.perf_counter() - started)
    started = time.perf_counter()
    sum6 = np.abs(X).sum(axis=1)
    print("sum6 seconds", time.perf_counter() - started)
    i = 0
    acc = []
    masked = []
    pool = {}
    for name in names:
        df = load(name)
        s, z, h, y = aggregate(df)
        j = i + len(y)
        assert (
            np.array_equal(df[cols].to_numpy(), X[i:j])
            and np.array_equal(y, Y[i:j])
            and np.allclose(s, sum6[i:j])
        )
        nn = neural[i:j]
        log_nn = logit(np.clip(nn.astype(float), 1e-12, 1.0 - 1e-12))
        deep = int(h >= 4.5)
        pr = profiles[deep][z]
        fields = dict(
            sum6=s,
            network=nn,
            vm=df.von_mises.to_numpy(),
            max_shear=df.stresses_full_max_shear.to_numpy(),
            pool=s * all_p[z] ** 0.25,
            pool_w05=s * np.sqrt(all_p[z]),
            by_map=s * np.sqrt(pr),
            reverse=s * np.sqrt(profiles[1 - deep][z]),
            depth_only=pr,
            coarse=s * (1 + ((z >= 5) == deep)),
            network_map=log_nn + 0.5 * np.log(pr),
        )
        for key, score in fields.items():
            pool.setdefault(key, []).append(score)
            acc.append(
                [
                    name[:16],
                    name[:10],
                    len(y),
                    int(y.sum()),
                    h * 5 + 2.5,
                    key,
                    auc(y, score),
                    effectiveness(y, score),
                ]
            )
        if y.sum() >= 2:
            ls = np.log(s)
            for key, p in [
                ("known_bit", bit),
                ("flipped", bit[np.where(np.arange(10) < 4, 4, 0)]),
                ("known_layer", full),
            ]:
                masked.append(
                    [name[:16], name[:10], key, evaluate(y, z, ls, 0.5 * np.log(p))]
                )
            for key in ["sum6", "network", "by_map", "pool", "pool_w05"]:
                masked.append(
                    [name[:16], name[:10], key, credit(y, fields[key]).mean()]
                )
        i = j
    assert i == len(Y)
    print(len(Y), Y.sum(), len(acc) // len(pool))
    a = pd.DataFrame(
        acc,
        columns=[
            "map",
            "region",
            "n",
            "positives",
            "peak_depth",
            "method",
            "auc",
            "recall10",
        ],
    )
    a.to_csv("by_map.csv", index=False)
    regions = a.groupby(["region", "method"])[["auc", "recall10"]].mean()
    results = regions.groupby("method").mean()
    results.columns = ["region_auc", "region_recall10"]
    results["map_auc"] = a.groupby("method").auc.mean()
    results["merged_auc"] = pd.Series(
        {k: auc(Y, np.concatenate(v)) for k, v in pool.items()}
    )
    results.to_csv("summary.csv")
    print(results.round(6))
    b = pd.DataFrame(masked, columns=["map", "region", "method", "auc"])
    b.to_csv("masked.csv", index=False)
    print(b.groupby(["region", "method"]).auc.mean().groupby("method").mean().round(6))
    base = regions.auc.unstack()
    rng = np.random.default_rng(20270101)
    out = []

    def diff(table, k, other):
        d = (table[k] - table[other]).to_numpy()
        lo, hi = np.quantile(
            rng.choice(d, (10000, len(d)), replace=True).mean(axis=1), [0.025, 0.975]
        )
        out.append([k, other, len(d), (d > 0).sum(), (d < 0).sum(), d.mean(), lo, hi])

    for k, other in [
        ("sum6", "network"),
        ("by_map", "sum6"),
        ("by_map", "network"),
        ("by_map", "pool_w05"),
        ("by_map", "reverse"),
        ("by_map", "coarse"),
        ("network_map", "network"),
    ]:
        diff(base, k, other)
    for other in ["sum6", "by_map", "known_layer", "flipped", "pool_w05"]:
        diff(b.groupby(["region", "method"]).auc.mean().unstack(), "known_bit", other)
    out = pd.DataFrame(
        out, columns=["a", "b", "groups", "wins", "losses", "delta", "p025", "p975"]
    )
    out.to_csv("pairs.csv", index=False)
    print(out.round(5).to_string(index=False))


if __name__ == "__main__":
    run()
