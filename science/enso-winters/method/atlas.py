from base import *
from scipy.ndimage import uniform_filter


def make(name):
    A = field(name)
    Y = labels(name).reshape(len(A), -1, 12)
    # All monthly features below are spatial or causal operations.
    # 15 degrees lat x 25 degrees lon, centre spacing 5 x 10
    B = uniform_filter(
        A,
        size=(1, 1, 1, 3, 5),
        mode=("nearest", "nearest", "nearest", "nearest", "wrap"),
    )[:, :, :, 3:20, ::2].copy()
    X = cut(B)
    V = X.mean(3)
    G = X[:, :, :, 2] - X[:, :, :, 0]
    del X
    z = np.concatenate([V, G], axis=3)
    np.savez(name + "patch.npz", X=z, Y=Y)


def data(name):
    u = np.load(name + "patch.npz")
    return u["X"].astype(float), u["Y"]


def matrix(x):
    return x.reshape(-1, *x.shape[2:]) if x.ndim > 2 else x


def co(X, Y, w=2):
    n, l, m, d = X.shape
    x = X - X.mean(1, keepdims=True)
    y = Y - Y.mean(1, keepdims=True)
    g = (x * y[..., None]).mean(1)
    # Normalize model members before averaging
    q = (x * x).mean(1)
    d = (y * y).mean(1)[..., None]
    val = (g / np.sqrt(q * d + 0.03**2)).mean(0)
    a = np.arange(12)
    wts = np.exp(w * (np.cos(np.pi / 6 * (a[:, None] - a[None, :])) - 1))
    return wts @ val / wts.sum(1, keepdims=True)


def flatten(x):
    return x.reshape(*x.shape[:3], -1)


def step(x, y, ng=0, ns=0):
    # y normalized inside historical period
    return np.stack([co(x, y, w) for w in [0, 2, 8]], axis=0)


def prep():
    for n in ["GODAS", "SODA", "CMIP5"]:
        make(n)
        x, y = data(n)
        h = flatten(x)
        if n == "GODAS":
            R = []
            for year in range(1982, 2018):
                j = year - 1982
                # Last accessible full cycle for earliest season is year-3.
                b = max(0, j - 2)
                arr = []
                for l in [8, 16, 60]:
                    a = max(0, b - l)
                    if b - a >= 5:
                        arr.append(step(h[:, a:b], y[:, a:b]))
                    else:
                        arr.append(np.zeros((3, 12, h.shape[3])))
                R.append(np.stack(arr))
            np.save("online.npy", np.stack(R))
        if n == "SODA":
            np.save(
                "sub.npy",
                np.stack(
                    [
                        step(h[:, i : i + 25], y[:, i : i + 25])
                        for i in range(0, 100, 25)
                    ]
                ),
            )
        np.save(
            n + "_map.npy", step(h[:, :18], y[:, :18]) if n == "GODAS" else step(h, y)
        )
        print(n, h.shape, flush=True)


if __name__ == "__main__":
    prep()
