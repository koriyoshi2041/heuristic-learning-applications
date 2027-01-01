from validate import *


def joint_data(z, prior, scale, vary, group):
    x, B, y, m, T = z
    V = m["traits"]
    R = m["raw"] * scale
    if vary:
        V = np.column_stack([V, V * np.clip(x[:, None] / 2, -1.5, 1.5) * vary])
    Y = np.column_stack([V, R])
    if prior == 0:
        offset = 0 * x
        B = np.column_stack([B, x, x * x])
    else:
        offset = 0.70 * x + 0.025 * x * x
        Y = np.column_stack([Y, x * 0.2 * prior, x * x * 0.055 * prior])
    if group is not None:
        Y = np.column_stack([Y, group])
    X = np.column_stack([B, Y])
    return X, B.shape[1], offset


def joint(d, z, F, prior, scale, vary, reg, robust=0, groups=0):
    group = (
        pd.get_dummies(d[["order", "family"]].fillna("_")).to_numpy(float) * groups
        if groups
        else None
    )
    X, m, offset = joint_data(z, prior, scale, vary, group)
    y = z[2] - offset
    a = np.eye(X.shape[1]) * reg
    a[:m, :m] = 0
    est = np.zeros(len(d))
    for i, j in F:
        A = X[i]
        b = y[i]
        coef = np.linalg.solve(A.T @ A + a, A.T @ b)
        if robust:
            for _ in range(3):
                w = np.minimum(1, robust / np.maximum(1e-12, abs(b - A @ coef)))
                coef = np.linalg.solve(A.T @ (A * w[:, None]) + a, A.T @ (b * w))
        est[j] = offset[j] + X[j] @ coef
    return est


def scan():
    rows = []
    for t in [1, 0]:
        d = getset(t)
        z = arrays(d, t)
        checks = fresh(d)
        for prior in [0, 1]:
            for scale in [0.25, 0.5, 1, 1.5]:
                for vary in [0, 1]:
                    for reg in [1, 3, 10, 30]:
                        for r in [0, 0.15]:
                            param = [prior, scale, vary, reg, r]
                            a = []
                            for key, F in checks.items():
                                idx = np.concatenate([j for i, j in F])
                                y = joint(d, z, F, *param)
                                a.append(np.mean((y[idx] - z[2][idx]) ** 2) ** 0.5)
                            rows.append([t, *param, *a, np.mean(np.square(a)) ** 0.5])
        allv = pd.DataFrame(
            rows,
            columns=[
                "temp",
                "prior",
                "scale",
                "vary",
                "reg",
                "robust",
                *checks.keys(),
                "all",
            ],
        )
        allv.to_csv(D / "mix-scan.csv", index=False)
        print(
            allv.query("temp==@t")
            .sort_values("all")
            .head(6)
            .round(5)
            .to_string(index=False),
            flush=True,
        )


if __name__ == "__main__":
    scan()
