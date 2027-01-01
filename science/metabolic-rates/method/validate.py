from challenge import *
from sklearn.model_selection import GroupKFold
from sklearn.ensemble import GradientBoostingRegressor


def fresh(d):
    groups = folds(d)
    for tag in ["family", "reference"]:
        g = d[tag].fillna("missing")
        b = list(GroupKFold(5).split(d, groups=g))
        assert all(not set(g[i]) & set(g[j]) for i, j in b)
        groups[tag] = b
    years = (
        d.reference.str.extractall(r"((?:19|20)\d{2})")[0].astype(int).groupby(level=0)
    )
    tr = years.max()
    te = years.min()
    groups["years"] = [
        (tr[tr < 1990].index.to_numpy(), te[te >= 1990].index.to_numpy())
    ]
    return groups


def allpred(d, t, F):
    z = arrays(d, t)
    x, B, y, m, T = z
    f = ["shrink", "traits", "size", 3] if t else ["shrink", "traits", "joint", 10]
    R = {
        "rule": predict(z, F, *f),
        "noShrink": predict(z, F, "curve", *f[1:]),
        "noInteraction": predict(z, F, f[0], f[1], "plain", f[3]),
        "fixed": predict(z, F, "shrink", "none", "plain", 30 if t else 100),
        "curve": predict(z, F, "curve", "none", "plain", 1),
        "law": predict(z, F, "law", "none", "plain", 1),
        "thermo": thermo(z, F),
    }
    for r in [1, 3, 10, 30, 100]:
        R["ridge" + str(r)] = predict(z, F, "curve", "raw", "plain", r)
        R["traits" + str(r)] = predict(z, F, "curve", "traits", "plain", r)
        R["thermo" + str(r)] = thermo(z, F, "raw", r)
    treeX = np.column_stack([B[:, 1:], x, m["raw"]])
    for fam, reg in [
        (
            "random",
            RandomForestRegressor(
                n_estimators=160, min_samples_leaf=3, random_state=31, n_jobs=1
            ),
        ),
        (
            "Extra",
            ExtraTreesRegressor(
                n_estimators=160, min_samples_leaf=3, random_state=31, n_jobs=1
            ),
        ),
        (
            "GB",
            GradientBoostingRegressor(
                n_estimators=80, max_depth=2, learning_rate=0.05, random_state=31
            ),
        ),
    ]:
        a = R["curve"].copy()
        for i, j in F:
            base = np.column_stack([B, x, x * x])
            fit = base[i] @ np.linalg.lstsq(base[i], y[i], rcond=None)[0]
            a[j] += reg.fit(treeX[i], y[i] - fit).predict(treeX[j])
        R[fam] = a
    hier = pd.get_dummies(d[["order", "family"]].fillna("_")).to_numpy(float)
    for feature, mode, form, reg, title in [
        ("raw", "plain", "curve", 10, "ridge"),
        (f[1], f[2], f[0], f[3], "rule"),
    ]:
        B0, V, term = design(z, form, feature, mode)
        for penalty in [1.0, 10.0]:
            X = np.column_stack([B0, V, hier * np.sqrt(reg / penalty)])
            M = reg * np.eye(X.shape[1])
            M[: B0.shape[1], : B0.shape[1]] = 0
            r = np.zeros(len(d))
            for i, j in F:
                r[j] = term[j] + X[j] @ np.linalg.solve(
                    X[i].T @ X[i] + M, X[i].T @ (y - term)[i]
                )
            R[title + "Tax" + str(int(penalty))] = r
    return R


def run():
    rows = []
    C = []
    for t in [1, 0]:
        d = getset(t)
        for key, F in fresh(d).items():
            idx = np.sort(np.concatenate([j for _, j in F]))
            R = allpred(d, t, F)
            df = d.assign(**R).iloc[idx]
            df.to_csv(D / f"{key}{t}.csv", index=False)
            g = (
                df[
                    "order"
                    if key in ["held", "byorder"]
                    else ("family" if key == "family" else "reference")
                ]
                .fillna("_")
                .to_numpy()
            )
            ids = np.unique(g, return_inverse=True)[1]
            l = ids.max() + 1
            w = np.random.default_rng(7333).multinomial(l, np.full(l, 1 / l), size=5000)
            n = w @ np.bincount(ids)

            def boo(label):
                return np.sqrt((w @ np.bincount(ids, (df[label] - df.y) ** 2)) / n)

            b = boo("rule")
            for label, s in R.items():
                rows.append([t, key, len(idx), label, *metrics(d, s, idx)])
                if label in [
                    "ridge10",
                    "ridge30",
                    "thermo10",
                    "noShrink",
                    "noInteraction",
                    "curve",
                    "traits3",
                    "GB",
                    "random",
                ]:
                    v = boo(label) - b
                    C.append([t, key, label, *np.quantile(v, [0.025, 0.975])])
            r = pd.DataFrame(rows, columns="temp split n model rmse mae macro".split())
            r.to_csv(D / "validation.csv", index=False)
            print(
                t,
                key,
                len(idx),
                r.query("temp==@t and split==@key and not model.str.contains('Tax')")
                .sort_values("rmse")
                .head(4)[["model", "rmse"]]
                .round(5)
                .values.tolist(),
                flush=True,
            )
            pd.DataFrame(C, columns="temp split baseline lower upper".split()).to_csv(
                D / "intervals.csv", index=False
            )


if __name__ == "__main__":
    run()
