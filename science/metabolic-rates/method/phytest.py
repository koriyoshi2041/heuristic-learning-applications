from tree_data import *
from scipy.optimize import minimize_scalar
from scipy.linalg import eigh
from sklearn.ensemble import (
    RandomForestRegressor,
    ExtraTreesRegressor,
    GradientBoostingRegressor,
)


def solve(X, y, i, npen, reg=10):
    R = np.eye(X.shape[1]) * reg
    R[:npen, :npen] = 0
    return X @ np.linalg.solve(X[i].T @ X[i] + R, X[i].T @ y[i])


def encoding(d, i):
    V = d[["Annual_temp", "Diurnal_temp_range", "Isothermality"]].copy()
    V = (V.fillna(V.iloc[i].median()) - V.iloc[i].mean()) / V.iloc[i].std()
    z = d[["Paternal_care", "Terrestriality"]].fillna("unknown")
    return np.column_stack([V, pd.get_dummies(z).to_numpy(float)])


def GLS(A, X, y, i, j):
    D, U, L = A
    Q = U.T @ X[i]
    v = U.T @ y[i]

    def calc(lam, return_fit=False):
        scale = 1 + lam * (D - 1)
        coef = np.linalg.lstsq((Q.T / scale) @ Q, Q.T @ (v / scale), rcond=1e-11)[0]
        res = v - Q @ coef
        if return_fit:
            fixed = X[j] @ coef
            conditional = fixed + lam * L @ (res / scale)
            return fixed, conditional, lam
        return len(i) * np.log((res / scale) @ res / len(i)) + np.log(scale).sum()

    lam = minimize_scalar(
        calc, bounds=(0, 0.99999), method="bounded", options={"xatol": 1e-5}
    ).x
    return calc(lam, True)


def predict(d, K, i, j, trees=True):
    x = d.wLogBody_mass.to_numpy() - 2.5
    y = d.wLogBMR.to_numpy()
    E = encoding(d, i)
    B = np.column_stack([np.ones(len(d)), x])
    C = np.column_stack([B, x * x])
    p = {}
    params = {}
    power = solve(B, y, i, 2)
    curve = solve(C, y, i, 3)
    p["power"] = power[j]
    p["nature"] = curve[j]
    p["three"] = 0.75 * x[j] + (y[i] - 0.75 * x[i]).mean()

    def physics(c):
        term = 2 / 3 * x + np.log10(1 + 10 ** (x / 3 + c))
        return term + np.mean(y[i] - term[i])

    m = minimize_scalar(
        lambda c: np.mean((y[i] - physics(c)[i]) ** 2), bounds=(-7, 5), method="bounded"
    )
    p["thermo"] = physics(m.x)[j]
    V = np.column_stack([B[:, 0], E])
    X = np.column_stack([B, E])
    Z = np.column_stack([C, E])
    p["olsTwoStep"] = power[j] + solve(V, y - power, i, 1, 1e-7)[j]
    p["olsJoint"] = solve(X, y, i, 2, 1e-7)[j]
    for r in [1, 3, 10, 30]:
        p[f"ridge{r}"] = solve(Z, y, i, 3, r)[j]
    term = 0.70 * x + 0.025 * x * x
    t = np.clip(x / 2, -1.5, 1.5)
    H = np.column_stack([B[:, 0], x * 0.20, x * x * 0.055, E])
    Hplus = np.column_stack(
        [H, E[:, 0] * t, (d.Terrestriality.fillna("_") == "aquatic").to_numpy() * t]
    )
    rule = term + solve(Hplus, y - term, i, 1)
    p["rule"] = rule[j]
    p["noEffect"] = term[j] + solve(H, y - term, i, 1)[j]
    p["noPrior"] = solve(np.column_stack([Z, Hplus[:, -2:]]), y, i, 3, 10)[j]
    if trees:
        for name, f in [
            (
                "forest",
                RandomForestRegressor(
                    n_estimators=120, min_samples_leaf=5, random_state=36, n_jobs=1
                ),
            ),
            (
                "extra",
                ExtraTreesRegressor(
                    n_estimators=120, min_samples_leaf=5, random_state=36, n_jobs=1
                ),
            ),
            (
                "boost",
                GradientBoostingRegressor(
                    n_estimators=80, max_depth=2, learning_rate=0.05, random_state=36
                ),
            ),
        ]:
            p[name] = curve[j] + f.fit(Z[i], y[i] - curve[i]).predict(Z[j])
    D, U = eigh(K[np.ix_(i, i)], check_finite=False)
    A = D, U, K[np.ix_(j, i)] @ U
    for label, design, offset in [
        ("paper", V, power),
        ("joint", X, 0 * x),
        ("curved", Z, 0 * x),
        ("ruleTree", B[:, :1], rule),
    ]:
        fixed, condition, lam = GLS(A, design, y - offset, i, j)
        p[label + "_fixed"] = fixed + offset[j]
        p[label] = condition + offset[j]
        params[label] = lam
    return p, params


def report():
    d, K = read()
    groups = d.Order.to_numpy()
    g = d.genus.to_numpy()
    idx = np.where(d.novel)[0]
    tr = np.where(~d.novel)[0]
    assert not set(g[tr]) & set(g[idx])
    checks = {
        "novel": [(tr, idx)],
        "taxgroup": [
            (np.where(groups != o)[0], np.where(groups == o)[0])
            for o in np.unique(groups)
        ],
    }
    rec = []
    pars = []
    C = []
    for name, folds in checks.items():
        scores = {}
        for k, (i, j) in enumerate(folds):
            p, v = predict(d, K, i, j)
            pars.append([name, k, len(i), len(j), *v.values()])
            for label, vals in p.items():
                scores.setdefault(label, np.full(len(d), np.nan))[j] = vals
        df = d[
            ["Species", "genus", "Order", "wLogBody_mass", "wLogBMR", "Terrestriality"]
        ].assign(**scores)
        df = df[df.power.notna()].copy()
        assert not df[list(scores)].isna().any().any()
        df.to_csv(OUT / f"phy-{name}.csv", index=False)
        blocks = {name: df}
        if name == "novel":
            blocks["strict"] = df[
                ~df.genus.isin(
                    "Neophoca Cephalopachus Mops Sauromys Nanger Trinomys Micoureus".split()
                )
            ]
        for key, r in blocks.items():
            ids = np.unique(
                r["Order" if key == "taxgroup" else "genus"], return_inverse=True
            )[1]
            l = ids.max() + 1
            W = np.random.default_rng(1281).multinomial(
                l, np.full(l, 1 / l), size=10000
            )
            N = W @ np.bincount(ids)
            E = r[list(scores)].subtract(r.wLogBMR, axis=0)

            def boot(k):
                return np.sqrt((W @ np.bincount(ids, E[k] ** 2)) / N)

            ref = boot("ruleTree")
            for k in scores:
                rec.append(
                    [
                        key,
                        k,
                        len(r),
                        np.mean(E[k] ** 2) ** 0.5,
                        E[k].abs().mean(),
                        np.mean(E[k]),
                    ]
                )
                C.append([key, k, *np.quantile(boot(k) - ref, [0.025, 0.975])])
            results = pd.DataFrame(rec, columns="split model n rmse mae bias".split())
            results.to_csv(OUT / "phy-results.csv", index=False)
            pd.DataFrame(C, columns="split model lo hi".split()).to_csv(
                OUT / "phy-ci.csv", index=False
            )
            print(
                results[results.split == key]
                .sort_values("rmse")
                .round(5)
                .to_string(index=False),
                flush=True,
            )
        pd.DataFrame(
            pars, columns="split fold ntrain ntest paper joint curved rule".split()
        ).to_csv(OUT / "lambda.csv", index=False)


if __name__ == "__main__":
    report()
