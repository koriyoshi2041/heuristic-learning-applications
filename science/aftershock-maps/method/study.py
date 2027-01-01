"""Score a location using either one stress tensor or a 3-D stress map."""

from pathlib import Path
import numpy as np, json, h5py
from scipy.special import expit
from scipy.stats import rankdata
import pandas as pd

D = Path(__file__).resolve().parent / "data"
cols = ["stresses_full_" + c for c in ("xx", "yy", "xy", "xz", "yz", "zz")]


def split(k):
    return json.loads((D / (k + ".json")).read_text())


def load(name):
    path = D / "small" / (name + ".npz")
    if not path.exists():
        return pd.read_csv(D / "maps" / name, float_precision="round_trip")
    with np.load(path) as b:
        return pd.DataFrame(
            {k: np.tile(b[k], 10) if k in ("x", "y") else b[k] for k in b}
        )


def network(x):
    # Transcription of the authors' Keras model. No retraining.
    with h5py.File(D / "TheBestWeights.h5") as f:
        layers = [
            tuple(
                f[f"model_weights/dense_{i}/dense_{i}/" + k][:]
                for k in ("kernel", "bias")
            )
            for i in range(50, 57)
        ]

    def forward(a):
        a = np.abs(a) / 1e6
        a = np.concatenate((a, -a), axis=1).astype("float32")
        for w, b in layers[:-1]:
            a = np.tanh(a @ w + b)
        w, b = layers[-1]
        return expit(a @ w + b).ravel()

    return np.concatenate([forward(a) for a in np.array_split(x, 1 + len(x) // 32768)])


def auc(y, s):
    n = y.sum()
    assert n > 0 and n < len(y) and np.isfinite(s).all()
    return (rankdata(s)[y].sum() - n * (n + 1) / 2) / (n * (len(y) - n))


def features(d):
    x = d[cols].to_numpy()
    xx, yy, xy, xz, yz, zz = x.T
    s = np.abs(x).sum(axis=1)
    h = np.hypot(xx - yy, 2 * xy)
    v = np.hypot(xz, yz)
    return dict(
        sum6=s,
        max1=np.abs(x).max(axis=1),
        vm=d.von_mises.to_numpy(),
        vertical=v,
        horizontal=h,
        verticalNormal=np.abs(zz),
        norm=np.sqrt(xx**2 + yy**2 + zz**2 + 2 * (xy**2 + xz**2 + yz**2)),
    )


def diagnosis(n):
    for name in split("Training")[:n]:
        d = load(name)
        y = (d.aftershocksyn > 0).to_numpy()
        fs = features(d)
        z = d.z.to_numpy()
        print(
            name[:16],
            len(y),
            int(y.sum()),
            int((-z).max() / 5000 + 0.5),
            *(f"{auc(y, f):.3f}" for f in fs.values()),
        )
        if y.sum() > 10:
            print(
                "  positive counts by depth",
                np.bincount((-z[y] // 5000).astype(int)).tolist(),
                " highest sum6 quintile",
                np.bincount(
                    (-z[fs["sum6"] >= np.quantile(fs["sum6"], 0.8)] // 5000).astype(int)
                ).tolist(),
            )


if __name__ == "__main__":
    diagnosis(sum((D / "maps" / p).exists() for p in split("Training")[:22]))
