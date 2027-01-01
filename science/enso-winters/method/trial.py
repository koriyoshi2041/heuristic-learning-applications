from base import *


def get(s):
    r = np.load(s + ".npz")
    return cut(r["x"]).astype(float), r["y"]


def feats(x, k=12, tr=0.5):
    u = x[..., :k]
    return np.concatenate(
        (u.mean(-3), (u[..., 2, :, :] - u[..., 0, :, :]) * tr), axis=-1
    ).reshape(*u.shape[:3], -1)


def months(m, w):
    md = np.cos((m - np.arange(12)) * np.pi / 6)
    return np.exp((md - 1) * w)


def fit(X, Y, G, w, a):
    # Fit different coefficients for each model, using neighboring starting months
    h, L, N, D = X.shape
    out = []
    mu = X.mean((1, 2), keepdims=True)
    X = X - mu
    for m in range(12):
        wt = np.tile(months(m, w), L)
        wt /= wt.sum()
        v = X.reshape(h, -1, D)
        z = v.transpose(0, 2, 1) * wt
        C = z @ v
        g = z @ Y.reshape(h, -1, 1)
        B = np.linalg.solve(
            C + a * np.eye(D)[None] * np.trace(C, axis1=1, axis2=2)[:, None, None] / D,
            g,
        )
        out.append((G[0, :, m] @ B)[..., 0])
    return np.stack(out, axis=2)


def dset():
    z, t = get("CMIP5")
    q, y = get("SODA")
    g, Y = get("GODAS")
    return z, t, q, y, g, Y[0]


def run():
    z, t, q, y, g, Y = dset()
    res = {}
    dev = []
    wts = {}
    for k in [4, 12, 24]:
        for tr in [0.0, 0.75]:
            x, X, G = [feats(v, k, tr) for v in (z, q, g)]
            for w in [2.0, 8.0]:
                for a in [0.1, 1.0, 10.0]:
                    name = f"{k}_{tr}_{w}_{a}"
                    sp = fit(X, y, G, w, a)[0]
                    rp = fit(x, t, np.concatenate([X, G], axis=1), w, a)
                    r = rp[:, :100]
                    sims = rp[:, 100:]
                    v = corr(r, y, 1).mean(1)
                    for kind, p in dict(
                        SODA=sp,
                        CMIP=sims.mean(0),
                        best5=sims[v.argsort()[-5:]].mean(0),
                        blend=(sims.mean(0) + sp) / 2,
                    ).items():
                        tag = name + "_" + kind
                        res[tag] = p
                        dev.append([tag, *metrics(p[:18], Y[:18])])
                    wts[name] = v
    pd.DataFrame(dev, columns=["model", "DJF", "season12", "pooled"]).to_csv(
        "trial_dev.csv", index=False
    )
    np.savez_compressed("trial.npz", **res)
    for target in ["DJF", "season12"]:
        ds = pd.read_csv("trial_dev.csv").sort_values(target, ascending=False)
        print(ds.head(3))
        print(ds.groupby(ds.model.str.split("_").str[-1])[["DJF", "season12"]].mean())
    print(
        "sim model transferability skill (SODA only)",
        np.mean(list(wts.values()), 0).round(3),
    )


if __name__ == "__main__":
    run()
