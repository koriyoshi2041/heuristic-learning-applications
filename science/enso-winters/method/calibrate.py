from base import *
from phase import pack, cycle
from feedback import trend, scores
from scipy.special import expit


def trace(x, y, g, alpha=0.15, w=3.0, order=2):
    A = np.stack([cycle(x, y, m, alpha, w, order) for m in range(12)])
    T = g.shape[1] - 24
    t = np.arange(7, 7 + T)
    p = []
    for month in range(12):
        v = np.broadcast_to(g[0, t[month::12]], (len(x), T // 12, g.shape[-1]))
        result = []
        for l in range(25):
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


def climate(y):
    f = y.reshape(len(y), -1, 12)[:, :, -1]
    lag = corr(f[:, 1:], f[:, :-1], axis=1)
    lag2 = corr(f[:, 2:], f[:, :-2], axis=1)
    masks = np.stack([np.argsort(a)[7:14] for a in [lag, lag2]])
    w = np.bincount(masks.ravel(), minlength=21) / 14
    return w


def run():
    a, b = pack("CMIP5", 24)
    g, y = pack("GODAS", 24)
    s, t = pack("SODA", 24)
    w = climate(b)
    Y = labels("GODAS")
    T = labels("SODA")
    f = trace(a, b, s)
    h = trace(a, b, g)
    np.testing.assert_allclose(
        h, np.load("paths.npz")["24_0.15_2"][..., :25], atol=1e-5
    )
    np.savez_compressed("regime_soda.npz", soda=f, godas=h, w=w)


def adjustments():
    z = np.load("regime_soda.npz")
    S = z["soda"]
    G = z["godas"]
    w = z["w"]
    Y = labels("GODAS")
    T = labels("SODA")

    def mass(a):
        return np.einsum("i,ijkl->jkl", w, a)

    def temp(a):
        m = mass(a)
        u = mass(a * a) - m * m
        return np.concatenate(
            [m, np.sqrt(u.clip(0.0001)), np.abs(m), m * np.sqrt(u.clip(0.0001))],
            axis=-1,
        )

    output = {}
    for k in [25, 50, 100]:
        s = temp(S)[..., :k]
        g = temp(G)[..., :k]
        for mu in [0.01, 0.1, 1.0, 10.0]:
            for phi in [0.0, 2.0, 8.0]:
                m = np.arange(12)
                x = s.reshape(-1, k)
                y = T.ravel()
                x = x - x.mean(0)
                y = y - y.mean()
                P = []
                for i in m:
                    v = np.tile(np.exp(phi * (np.cos((i - m) * np.pi / 6) - 1)), len(s))
                    V = x.T * (v / v.sum())
                    M = V @ x
                    B = np.linalg.solve(M + np.eye(k) * mu * np.trace(M) / k, V @ y)
                    P.append((g[:, i] - s.mean((0, 1))) @ B)
                output[f"{k}_{mu}_{phi}"] = np.stack(P, axis=1)
    x = np.stack(list(output.values()), -1)
    v = mass(G)[:, :, 16:19].mean(-1)
    out = [x]
    keys = np.array(list(output))
    for j in [0.25, 0.5, 0.75]:
        blend = x * j + (1 - j) * v[..., None]
        out.append(blend)
    tags = np.concatenate(
        [np.char.add(str(j) + "_", keys) for j in [1.0, 0.25, 0.5, 0.75]]
    )
    a = np.concatenate(out, -1)
    p = np.concatenate([a, a - trend(a, 72)], -1)
    tags = np.r_[tags, np.char.add("d_", tags)]
    table = pd.DataFrame(
        scores(p, Y), columns=["D1", "A1", "D2", "A2", "D", "A"], index=tags
    )
    table.to_csv("calibrate_dev.csv")
    np.savez_compressed("calibrate.npz", keys=tags, values=p)
    print(table.sort_values("D", ascending=False).head(6).round(3))
    print(table.sort_values("A", ascending=False).head(6).round(3))


if __name__ == "__main__":
    if not Path("regime_soda.npz").exists():
        run()
    adjustments()
