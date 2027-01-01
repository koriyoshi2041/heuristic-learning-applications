from phytest import *
from sklearn.model_selection import GroupKFold
from scipy.linalg import cho_factor, cho_solve


def corr(K, i, j, R, noise):
    h = K[np.ix_(i, i)].copy()
    h.flat[:: len(h) + 1] += noise
    return K[np.ix_(j, i)] @ cho_solve(
        cho_factor(h, check_finite=False), R, check_finite=False
    )


def new(d, K, i, j):
    p, _ = predict(d, K, i, j)
    x = d.wLogBody_mass.to_numpy() - 2.5
    y = d.wLogBMR.to_numpy()
    E = encoding(d, i)
    C = np.column_stack([np.ones(len(d)), x, x * x])
    term = 0.70 * x + 0.025 * x * x
    t = np.clip(x / 2, -1.5, 1.5)
    H = np.column_stack(
        [
            C[:, 0],
            x * 0.20,
            x * x * 0.055,
            E,
            E[:, 0] * t,
            (d.Terrestriality.fillna("_") == "aquatic").to_numpy() * t,
        ]
    )
    rule = term + solve(H, y - term, i, 1)
    curve = solve(C, y, i, 3)
    Z = np.column_stack([C, E])
    forest = ExtraTreesRegressor(
        n_estimators=120, min_samples_leaf=5, random_state=36, n_jobs=1
    )
    extra = curve + forest.fit(Z[i], y[i] - curve[i]).predict(Z)
    assert np.allclose(extra[j], p["extra"]) and np.allclose(rule[j], p["rule"])
    for c in ["paper", "ruleTree", "curved", "rule"]:
        p[c + "Mix"] = (p[c] + extra[j]) * 0.5
    # Shared departures concentrate in clades of roughly 25 descendants; no free intercept.
    R = np.column_stack([y - rule, y - extra, y - curve])[i]
    for suffix, m in [("far", 1), ("medium", 8), ("near", 32), ("local", 128)]:
        B = K**m
        a, b, c = corr(B, i, j, R, 1).T
        p["rule_" + suffix] = rule[j] + a
        p["extra_" + suffix] = extra[j] + b
        p["curve_" + suffix] = curve[j] + c
        p["blend_" + suffix] = 0.5 * (p["rule_" + suffix] + p["extra_" + suffix])
    p["hybrid"] = 0.5 * (p["blend_medium"] + p["blend_near"])
    return p


def run():
    d, K = read()
    g = d.genus.to_numpy()
    o = d.Order.to_numpy()
    schemes = {
        "novel": [(np.where(~d.novel)[0], np.where(d.novel)[0])],
        "taxgroup": [(np.where(o != v)[0], np.where(o == v)[0]) for v in np.unique(o)],
    }
    for s in range(1801, 1807):
        schemes[str(s)] = list(
            GroupKFold(5, shuffle=True, random_state=s).split(d, groups=g)
        )
    rows = []
    allpred = {}
    for k, folds in schemes.items():
        z = {}
        for i, j in folds:
            if k != "taxgroup":
                assert not set(g[i]) & set(g[j])
            for key, v in new(d, K, i, j).items():
                z.setdefault(key, np.full(len(d), np.nan))[j] = v
        df = d[["Species", "genus", "Order", "wLogBMR"]].assign(**z).dropna()
        assert len(df) == (41 if k == "novel" else 801)
        df.to_csv(OUT / f"kin-{k}.csv", index=False)
        blocks = {k: df}
        if k == "novel":
            blocks["strict"] = df[
                ~df.genus.isin(
                    "Neophoca Cephalopachus Mops Sauromys Nanger Trinomys Micoureus".split()
                )
            ]
        for sub, r in blocks.items():
            err = r[list(z)].subtract(r.wLogBMR, axis=0)
            if sub not in ["novel", "strict", "taxgroup"]:
                allpred[sub] = err
            for key in z:
                rows.append(
                    [sub, key, np.mean(err[key] ** 2) ** 0.5, err[key].abs().mean()]
                )
            print(
                sub,
                (err.pow(2).mean() ** 0.5).sort_values().head(7).to_dict(),
                flush=True,
            )
            pd.DataFrame(rows, columns="split model rmse mae".split()).to_csv(
                OUT / "kin-scores.csv", index=False
            )
    ids = np.unique(g, return_inverse=True)[1]
    n = ids.max() + 1
    W = np.random.default_rng(769).multinomial(n, np.full(n, 1 / n), size=5000)
    N = W @ np.bincount(ids)
    meanerr = sum(x**2 for x in allpred.values()) / len(allpred)
    boot = np.sqrt(
        (W @ np.array([np.bincount(ids, col) for col in meanerr.values.T]).T)
        / N[:, None]
    )
    delta = boot - boot[:, [meanerr.columns.get_loc("hybrid")]]
    res = (meanerr.mean() ** 0.5).to_frame("rmse")
    res["mae"] = pd.concat(list(allpred.values())).abs().mean()
    res["lo"], res["hi"] = np.quantile(delta, [0.025, 0.975], axis=0)
    res["wins"] = np.stack(
        [x.pow(2).mean() > x.hybrid.pow(2).mean() for x in allpred.values()]
    ).sum(0)
    res.sort_values("rmse").to_csv(OUT / "kin-summary.csv")


if __name__ == "__main__":
    run()
