from develop import *
from scipy.optimize import minimize_scalar

D = ROOT / "challenge"


def arrays(d, t):
    x, B, y, order, m = train_arrays(d, t)
    temp = B[:, 1] / 2.5 if t else np.zeros(len(d))
    return x, B, y, m, temp


def design(z, form, feat, mode):
    x, B, y, m, T = z
    add = np.zeros(len(x))
    if form == "curve":
        B = np.column_stack([B, x, x * x])
    if form == "power":
        B = np.column_stack([B, x])
    if form == "hinge":
        B = np.column_stack([B, x, np.minimum(x + 0.32, 0)])
    if form == "thermal":
        B = np.column_stack([B, x, x * x, T**2, T * x])
    if form == "law":
        add = (2 / 3) * x + np.log10(1 + 0.18 * 10 ** (x / 3))
    if form == "shrink":
        add = 0.70 * x + 0.025 * x * x
    if form == "sqrt":
        B = np.column_stack([B, x, np.sqrt(x * x + 1)])
    v = m[feat]
    if mode == "size":
        v = np.column_stack([v, v * np.clip(x[:, None] / 2, -1.5, 1.5)])
    if mode == "heat":
        v = np.column_stack([v, v * T[:, None] * 0.5])
    if mode == "vary":
        v = np.column_stack(
            [v, v * np.clip(x[:, None] / 2, -1.5, 1.5), v * T[:, None] * 0.5]
        )
    if mode == "joint":
        h = m["traits"]
        i, j = np.triu_indices(h.shape[1], 1)
        v = np.column_stack([v, h[:, i] * h[:, j]])
    if form == "shrink":
        v = np.column_stack([v, x * 0.20, x * x * 0.055])
    return B, v, add


def predict(z, folds, form, feat, mode, reg):
    B, v, add = design(z, form, feat, mode)
    X = np.column_stack([B, v])
    y = z[2] - add
    R = np.eye(X.shape[1]) * reg
    R[: B.shape[1], : B.shape[1]] = 0
    out = np.zeros(len(y))
    for i, j in folds:
        b = np.linalg.solve(X[i].T @ X[i] + R, X[i].T @ y[i])
        out[j] = X[j] @ b + add[j]
    return out


def thermo(z, folds, feat="none", reg=10):
    x, B, y, m, T = z
    X = np.column_stack([B, m[feat]])
    R = np.eye(X.shape[1]) * reg
    R[: B.shape[1], : B.shape[1]] = 0
    out = np.zeros(len(y))
    for i, j in folds:
        inv = np.linalg.solve(X[i].T @ X[i] + R, X[i].T)

        def fit(c, full=False):
            base = 2 * x / 3 + np.log10(1 + 10 ** (c + x / 3))
            coef = inv @ (y - base)[i]
            if full:
                return X[j] @ coef + base[j]
            return np.sum((X[i] @ coef - (y - base)[i]) ** 2) + coef @ R @ coef

        m0 = minimize_scalar(fit, bounds=(-7, 5), method="bounded")
        out[j] = fit(m0.x, True)
    return out


def metrics(d, p, idx):
    err = (p - d.y.to_numpy())[idx]
    q = pd.DataFrame(dict(err=err**2, o=d.order.to_numpy()[idx]))
    return (
        np.sqrt(np.mean(err**2)),
        np.mean(abs(err)),
        np.sqrt(q.groupby("o").err.mean().mean()),
    )


def folds(d):
    g = d.order.to_numpy()
    return {
        "held": [(np.where(~d.test)[0], np.where(d.test)[0])],
        "byorder": [(np.where(g != o)[0], np.where(g == o)[0]) for o in np.unique(g)],
    }


def configs(t):
    for form in ["curve", "power", "hinge", "law", "shrink", "sqrt"] + (
        ["thermal"] if t else []
    ):
        for feat in ["raw", "traits", "none"]:
            for mode in ["plain", "size", "joint"] + (["heat", "vary"] if t else []):
                if feat == "none" and mode != "plain":
                    continue
                for reg in [1, 3, 10, 30, 100]:
                    if feat == "none" and reg != 3 and form != "shrink":
                        continue
                    yield form, feat, mode, reg


def develop():
    rows = []
    for t in [1, 0]:
        d = getset(t)
        z = arrays(d, t)
        for key, F in folds(d).items():
            idx = np.concatenate([j for _, j in F])
            for config in configs(t):
                s = predict(z, F, *config)
                rows.append([t, key, *config, *metrics(d, s, idx)])
            for feat in ["none", "raw", "traits"]:
                for k in [10] if feat == "none" else [1, 3, 10, 30]:
                    rows.append(
                        [
                            t,
                            key,
                            "thermo",
                            feat,
                            "plain",
                            k,
                            *metrics(d, thermo(z, F, feat, k), idx),
                        ]
                    )
        r = pd.DataFrame(
            rows, columns="temp split form feature mode reg rmse mae macro".split()
        )
        r.to_csv(D / "trial.csv", index=False)
        p = r[r.temp == t].pivot(
            index=["form", "feature", "mode", "reg"], columns="split", values="rmse"
        )
        print(t, p.sort_values("byorder").head(8).round(5).to_string(), flush=True)
        print(t, p.sort_values("held").head(8).round(5).to_string(), flush=True)
        print(
            p.reset_index().query("feature=='none'").round(4).to_string(index=False),
            flush=True,
        )


if __name__ == "__main__":
    develop()
