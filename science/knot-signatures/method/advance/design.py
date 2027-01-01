"""Compare two neighboring even candidates, in a common coordinate system."""

from explore import *
from scipy.special import expit


def make(d, coef, mode="more"):
    x, extra, g, q = features(d, coef)
    lower = np.floor(q / 2) * 2
    # propose the even numbers directly to each side of the initial estimate
    mid = lower + 1
    if mode == "plain":
        return d.drop(columns="signature").values, g, q, lower
    if mode == "small":
        return np.c_[x, q - mid], g, q, lower
    if mode == "more":
        return np.c_[x, extra, q - mid], g, q, lower
    phi = x[:, 3]
    cs = x[:, 5]
    u = x[:, 9]
    v = x[:, 8]
    L = x[:, 7]
    h = x[:, 2]
    V = x[:, 10]
    s = x[:, 17]
    nu = L * v / (u * u + v * v)
    # Natural slope plus vertical cusp shape.
    gate = mid * 2
    dx = 2 * s - gate
    delta = np.c_[
        s - mid,
        dx / nu,
        dx * nu,
        (dx**2 + nu**2) ** 0.5,
        mid,
        h * phi,
        phi / (np.pi * h),
        np.sin(phi) / (np.cosh(h) - np.cos(phi)),
        np.sin(2 * phi) / (np.cosh(2 * h) - np.cos(2 * phi)),
        np.sin(3 * phi) / (np.cosh(3 * h) - np.cos(3 * phi)),
        phi * np.exp(-h),
        np.cos(2 * np.pi * cs * 2),
        np.cos(np.pi * s),
        np.sin(np.pi * s),
        np.sin(phi + np.pi * s),
        np.sin(phi - np.pi * s),
        np.sin(4 * np.pi * cs + np.pi * s),
        np.sin(4 * np.pi * cs - np.pi * s),
        np.exp(-h) * np.cos(phi),
        np.exp(-h) * np.sin(phi),
        L * u / (u * u + v * v) - np.round(L * u / (u * u + v * v)),
        (u * u + v * v) * mid / L,
        np.log(V),
        s / V,
        mid / V,
        np.sin(2 * np.pi * cs * 4),
        np.cos(2 * np.pi * cs * 4),
        L * (v - 0.9),
        L * abs(u),
    ]
    if mode == "base":
        return np.c_[x, extra, q - mid, delta[:, :12]], g, q, lower
    return np.c_[x, extra, q - mid, delta], g, q, lower


def setup(a, d, mode, coef=None):
    if coef is None:
        coef = np.linalg.lstsq(simple(a), a.signature.to_numpy(), rcond=None)[0]
    x, g, q, lower = make(a, coef, mode)
    xt, gt, qt, lt = make(d, coef, mode)
    y = (a.signature.to_numpy() * g > lower).astype(int)
    return x, y, xt, gt, qt, lt


def fromscore(p, gt, lt):
    return (lt + 2 * (p >= 0.5)) * gt


def fit_xgb(
    x,
    y,
    t,
    seed=2,
    depth=6,
    trees=400,
    eta=0.1,
    subsample=1.0,
    columns=1.0,
    reg=1,
    min_child=5,
):
    m = XGBClassifier(
        n_jobs=2,
        max_depth=depth,
        n_estimators=trees,
        learning_rate=eta,
        tree_method="hist",
        min_child_weight=min_child,
        reg_lambda=reg,
        random_state=seed,
        colsample_bytree=columns,
        subsample=subsample,
    )
    m.fit(x, y)
    return m.predict_proba(t)[:, 1]


def fit_lgb(
    x, y, t, seed=2, leaves=31, trees=600, eta=0.08, subsample=0.85, columns=0.8, reg=1
):
    from lightgbm import LGBMClassifier

    m = LGBMClassifier(
        n_jobs=2,
        num_leaves=leaves,
        n_estimators=trees,
        learning_rate=eta,
        subsample_freq=1,
        reg_lambda=reg,
        random_state=seed,
        colsample_bytree=columns,
        subsample=subsample,
        verbosity=-1,
    )
    m.fit(x, y)
    return m.booster_.predict(t, num_threads=2)


if __name__ == "__main__":
    a, b, _ = data()
    results = {}
    for mode in ["more", "base", "full", "small"]:
        x, y, t, g, q, l = setup(a, b, mode)
        for method, func, kw in [
            ("lgb", fit_lgb, {}),
            ("xgb", fit_xgb, {}),
            (
                "xgb_s",
                fit_xgb,
                dict(depth=7, trees=700, eta=0.065, columns=0.7, subsample=0.9),
            ),
        ]:
            p = func(x, y, t, **kw)
            results[mode + "_" + method] = p
            print(
                mode,
                method,
                np.mean(fromscore(p, g, l) == b.signature.values),
                np.mean(
                    fromscore(np.mean(list(results.values()), axis=0), g, l)
                    == b.signature.values
                ),
                flush=True,
            )
            np.savez_compressed("dev_trees.npz", **results)
