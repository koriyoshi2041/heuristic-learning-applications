from prepare import *
from scipy.optimize import minimize
from scipy.linalg import cho_factor, cho_solve


def kernel(h, dt):
    w, a, p, tau, l = h
    return (a * a) * np.exp(
        -0.5 * (dt / tau) ** 2 - 2 * np.sin(np.pi * dt / p) ** 2 / (l * l)
    )


def model(a, start, fixed=False):
    t, y, e, g = a.T
    X = offsets(g)
    t0 = t[0]
    t = t - t0

    def solve(z, full=False):
        h = z[:5]
        P = 11.18 + 0.01 * z[5]
        A = np.c_[np.cos(2 * np.pi * t / P), np.sin(2 * np.pi * t / P), X]
        K = kernel(h, t[:, None] - t) + np.diag(e * e + h[0] ** 2)
        L = cho_factor(K, lower=True)
        H = cho_solve(L, A).T
        m = H @ A
        b = np.linalg.solve(m, H @ y)
        r = y - A @ b
        if full:
            return dict(
                P=P,
                K=np.linalg.norm(b[:2]),
                T=t0 + P * np.arctan2(b[1], b[0]) / (2 * np.pi),
                h=h,
            )
        return (
            0.5 * (r @ cho_solve(L, r) + np.linalg.slogdet(m)[1])
            + np.log(np.diag(L[0])).sum()
        )

    if fixed:
        bounds = [(v, v) for v in start]
    else:
        bounds = [(0.1, 3), (0.3, 4), (77, 92), (22, 400), (0.25, 2)]
    r = minimize(
        solve,
        np.r_[start, 0.4],
        method="L-BFGS-B",
        bounds=bounds + [(-0.45, 1.6)],
        options={"maxiter": 75},
    )
    return solve(r.x, True), r.fun


def load_models(a):
    choices = []
    for h in [
        (1.0, 1.5, 84.0, 100.0, 0.7),
        (0.6, 1.7, 83.0, 55.0, 0.5),
        (0.9, 1.2, 87.0, 200.0, 1.0),
    ]:
        m, score = model(a, h)
        choices.append((score, m))
    mfix, _ = model(a, (1.0, 1.5, 84.0, 100.0, 0.7), True)
    return {"qp": min(choices, key=lambda v: v[0])[1], "fix": mfix}


def cal(t, y, e, p, h, n, mode):
    y = y[:n] - p[:n]
    u = t[:n]
    m = y.mean()
    if mode == "mean":
        return p + m
    if mode == "median":
        return p + np.median(y)
    if mode == "time":
        w = np.r_[np.diff(u), 0] + np.r_[0, np.diff(u)]
        return p + y @ w / w.sum()
    if mode == "bins":
        d = np.abs(u[:, None] - u)
        w = 1 / (1 + (d < 5).sum(1) - 1)
        return p + y @ w / w.sum()
    if mode.startswith("gap"):
        # Prediction before the next point: weight each measurement by the time to its nearest neighbor.
        d = np.abs(u[:, None] - u) + np.eye(n) * 1e5
        w = (d.min(1).clip(0.1, 8) + 0.2) ** float(mode[3:])
        return p + y @ w / w.sum()
    K = kernel(h, u[:, None] - u) + np.diag(e[:n] ** 2 + h[0] ** 2)
    w = np.linalg.solve(K, np.ones(n))
    off = y @ w / w.sum()
    if mode == "offset":
        return p + off
    gp = kernel(h, t[:, None] - u) @ np.linalg.solve(K, y - off)
    if mode == "qp":
        return p + off + gp
    if mode == "half":
        return p + off + 0.5 * gp
    raise ValueError(mode)


def bench(d, models, subset="dev"):
    out = []
    vals = []
    for name, m in models.items():
        h = models["qp"]["h"] if "h" not in m else m["h"]
        for mode in [
            "mean",
            "median",
            "time",
            "bins",
            "gap0.5",
            "gap1",
            "offset",
            "qp",
            "half",
        ]:
            for k, te in d.items():
                t, y, e, g = te.T
                p = wave(m, t)
                yhat = cal(t, y, e, p, h, 5, mode)
                for ti, yi, ph in zip(t[5:], y[5:], yhat[5:]):
                    vals.append([k.split("_")[0], k, name, mode, ti, yi, ph, yi - ph])
    v = pd.DataFrame(
        vals,
        columns=["set", "part", "model", "cal", "time", "truth", "forecast", "res"],
    )
    v["mse"] = v.res**2
    v["mae"] = abs(v.res)
    z = v.groupby(["model", "cal", "set"])[["mse", "mae"]].mean()
    z["rmse"] = np.sqrt(z.mse)
    s = z.rmse.unstack("set")
    v.to_csv(subset + "_prediction.csv", index=False)
    s.to_csv(subset + "_score.csv")
    print(
        s.loc[
            (["GLS", "rule", "jitter", "qp", "fix"], ["mean", "bins", "qp", "offset"]),
            :,
        ].round(5)
    )
    return s


if __name__ == "__main__":
    a, b = old()
    models = load_models(a)
    print(models, flush=True)
    s = bench(dict(PRD=b, **esp()), {**params(), **models})
    print(s.sort_values("RVTM").head(6))
