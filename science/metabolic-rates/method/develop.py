from input import *
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor


def train_arrays(df, t):
    x = df.x.to_numpy() - 2.5
    basis = np.ones((len(df), 1))
    if t:
        basis = np.column_stack([basis, (1 / (df.temp + 273.15) - 1 / 310) * 1e5])
    orders = df.order.to_numpy()
    raw = pd.get_dummies(df[eco]).to_numpy(float)
    w = df.Torpor.str.rstrip("?")
    signals = (
        np.column_stack(
            [
                df.Substrate == "AQ",
                df.Food.isin(["A/T", "A/Y"]),
                df.Habitat.isin(["D", "X/D"]),
                w.isin(["HIB", "Y"]),
                df.Climate.isin(["TR", "T/TR"]),
                df.Substrate.isin(["B", "FOSS"]),
                df.Mountains == "Y",
                df.Islands == "Y",
            ]
        )
        * 1.0
    )
    mats = {
        "raw": raw,
        "basic": signals[:, :4],
        "traits": signals,
        "both": np.column_stack([raw, signals * 2]),
        "none": np.empty((len(df), 0)),
    }
    return x, basis, df.y.to_numpy(), orders, mats


def model(z, itr, ix, form="curve", features="none", reg=0, pool=0, forest=""):
    x, B, y, order, mats = z
    term = np.zeros(len(x))
    h = np.minimum(x + 2.5 - np.log10(150), 0)
    if form == "curve":
        B = np.column_stack([B, x, x * x])
    if form == "power":
        B = np.column_stack([B, x])
    if form == "knee":
        B = np.column_stack([B, x, h])
    if form in ("three", "two", "hinge", "knots"):
        term = x * (2 / 3 if form == "two" else 0.75)
        if form == "hinge":
            B = np.column_stack([B, h])
        if form == "knots":
            term -= h / 12
    yy = y - term
    X = np.column_stack([B, mats[features]])
    if pool:
        # Per-order intercept absorbs the non-transferable part of in-sample residuals.
        # No test order is predicted with an estimated order intercept.
        X = np.column_stack([X, pd.get_dummies(order).to_numpy(float) * pool])
    w = np.full(X.shape[1], reg, dtype=float)
    w[: B.shape[1]] = 0
    A = X[itr]
    if not reg:
        coef = np.linalg.lstsq(A, yy[itr], rcond=None)[0]
    else:
        coef = np.linalg.solve(A.T @ A + np.diag(w), A.T @ yy[itr])
    pred = term + X @ coef
    if forest:
        method = ExtraTreesRegressor if forest == "extra" else RandomForestRegressor
        f = method(
            n_estimators=120,
            random_state=17493,
            max_features=0.75,
            min_samples_leaf=2,
            n_jobs=1,
        )
        attrs = np.column_stack([B[:, 1:], x, mats["raw"]])
        f.fit(attrs[itr], (y - pred)[itr])
        pred[ix] += f.predict(attrs[ix])
    return pred[ix]


def configs():
    for f in ["curve", "three", "two", "power", "knee", "hinge", "knots"]:
        yield f, (f,)
    for f in ("extra", "random"):
        yield f, ("curve", "none", 0, 0, f)
    for f in ("curve", "power", "hinge", "three", "knots"):
        for m in ("raw", "traits", "basic", "both"):
            for a in (0.3, 1, 3, 10, 30, 100):
                for p in (0, 1, 3):
                    yield f"{f}/{m}/{a}/{p}", (f, m, a, p)


def getset(t):
    d = get()
    return (d.dropna(subset=["temp"]) if t else d).reset_index(drop=True)


def select(t):
    d = getset(t)
    d = d.loc[~d.test].reset_index(drop=True)
    z = train_arrays(d, t)
    g = d.order.to_numpy()
    folds = [(g != o, g == o) for o in np.unique(g)]
    out = []
    for key, config in configs():
        yhat = np.zeros(len(d))
        for i, j in folds:
            yhat[j] = model(z, i, j, *config)
        err = (yhat - z[2]) ** 2
        out.append(
            [
                key,
                err.mean() ** 0.5,
                np.mean([err[j].mean() for i, j in folds]) ** 0.5,
                np.sqrt(err).mean(),
            ]
        )
    r = pd.DataFrame(out, columns=["name", "rmse", "macro", "mae"]).sort_values("rmse")
    r.to_csv(ROOT / f"data/dev{t}.csv", index=False)
    for family in [
        "^([^/]+)$",
        "^curve/raw/[^/]+/0$",
        "/(basic|traits|both)/",
        "/raw/",
    ]:
        a = r.loc[r.name.str.contains(family.replace("(", "(?:"))]
        print(
            t,
            family,
            a.head(10 if family.startswith("^(") else 3).to_string(index=False),
            flush=True,
        )


if __name__ == "__main__":
    for t in (1, 0):
        select(t)
