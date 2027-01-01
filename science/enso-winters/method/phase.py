from base import *


def smooth(t, m, w):
    return np.exp((np.cos((t - m) * np.pi / 6) - 1) * w)


def pack(name, k):
    r = np.load(name + ".npz")
    v = r["x"][..., :k]
    y = r["y"]
    f = np.concatenate([v[:, :, :, :], v[:, :, :, :]], axis=2)
    f[:, :, 0:2] = v
    f[:, 2:, 2:] = 0.5 * (v[:, 2:] - v[:, :-2])
    f[:, :2, 2:] = 0
    f = f.reshape(*v.shape[:2], -1).astype(float)
    return f, y.reshape(len(f), -1)


def cycle(X, Y, month, alpha, width, order=1):
    # Learn month-by-month state transition, pooling the same seasons
    n, t, d = X.shape
    wt = smooth(np.arange(2, t - 1), month, width)
    wt = wt / wt.sum()
    V = X[:, 2:-1]
    W = X[:, 3:]
    if order == 2:
        Q = np.stack(
            [V[:, :, i] * V[:, :, j] for i in range(4) for j in range(i, 4)], axis=2
        )
        V = np.concatenate((V, Q), axis=2)
    Z = V.swapaxes(1, 2) * wt
    C = Z @ V
    B = np.linalg.solve(
        C
        + np.eye(C.shape[-1])[None]
        * np.trace(C, axis1=1, axis2=2)[:, None, None]
        / d
        * alpha,
        Z @ (W - X[:, 2:-1]),
    )
    return B


def forward(x, y, g, alpha, w, order):
    n = x.shape[0]
    A = np.stack([cycle(x, y, m, alpha, w, order) for m in range(12)])
    # 1982-2017 all start dates
    t = np.arange(7, 7 + 36 * 12)
    p = []
    for month in range(12):
        v = np.broadcast_to(g[0, t[month::12]], (len(x), 36, g.shape[-1]))
        result = []
        for l in range(27):
            b = v
            if order == 2:
                q = np.stack(
                    [v[:, :, i] * v[:, :, j] for i in range(4) for j in range(i, 4)],
                    axis=2,
                )
                b = np.concatenate((b, q), axis=2)
            v = np.clip(v + b @ A[(7 + month + l) % 12], -4, 4)
            result.append((v[:, :, 2] + 0.2 * (v[:, :, 1] + v[:, :, 3])) / 1.4)
        p.append(np.stack(result, axis=-1))
    return np.stack(p, axis=2)


def run():
    truth = labels("GODAS")
    out = {}
    for k in [4, 12, 24]:
        g, _ = pack("GODAS", k)
        for name in ["CMIP5", "SODA"]:
            x, y = pack(name, k)
            for order in [1, 2]:
                for a in [0.02, 0.15, 0.6]:
                    u = forward(x, y, g, a, 3.0, order)
                    tag = f"{k}_{name}_{order}_{a}"
                    out[tag] = u.mean(0)
    scores = []
    for k, p in out.items():
        p = p[:18]
        for i in range(11, 26, 2):
            f = p[:, :, i - 1 : i + 2].mean(2)
            scores.append([k, i + 1, *metrics(f, truth[:18])])
    s = pd.DataFrame(scores, columns=["model", "center", "DJF", "season12", "pooled"])
    s.to_csv("phase_dev.csv", index=False)
    np.savez_compressed("phase.npz", **out)
    print(s[s.center == 18].sort_values("season12", ascending=False).head(5))
    print(s.groupby("center")[["DJF", "season12"]].mean())


if __name__ == "__main__":
    run()
