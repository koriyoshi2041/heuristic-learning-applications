from zipfile import ZipFile
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import pandas as pd
import numpy as np


def load(subset):
    with ZipFile("kepler.zip") as f:
        a = pd.read_csv(f.open("exo" + subset + ".csv"), dtype="float32").values
    return a[:, 1:].copy(order="C"), a[:, 0].astype(int) - 1


def smooth(x, w):
    return uniform_filter1d(x, w, axis=1, mode="reflect")


def clean(x, w):
    # Remove local trend and rescale by a robust per-star noise estimate.
    out = smooth(x, w) - x
    scale = np.median(abs(out), axis=1, keepdims=True)
    return out / np.maximum(scale, 1.0e-6) / 1.4826


def features(x):
    y = clean(x, 61)
    f = {"amplitude": x.std(axis=1)}
    for w in [1, 5, 11]:
        v = smooth(y, w)
        scale = np.maximum(1.0e-5, np.median(abs(v), axis=1, keepdims=True) * 1.4826)
        v = v / scale
        for sign, label in [(1, "dip"), (-1, "bright")]:
            r = sign * v
            m = np.where(maximum_filter1d(r, 41, axis=1) == r, r, 0)
            top = np.sort(np.partition(m, -8, axis=1)[:, -8:])[:, ::-1]
            for i in [0, 1, 2, 4]:
                f[label + str(w) + "_" + str(i + 1)] = top[:, i]
        f["balance" + str(w)] = f["dip" + str(w) + "_3"] / np.maximum(
            0.2, f["bright" + str(w) + "_3"]
        )
        f["count" + str(w)] = (v > 4).sum(axis=1)
    return pd.DataFrame(f)


if __name__ == "__main__":
    x, y = load("Train")
    print(x.shape, y.sum(), np.isfinite(x).all())
    f = features(x)
    f["label"] = y
    f.to_csv("kepler_dev.csv", index=False)
    print(f.groupby("label").quantile([0.25, 0.5, 0.75, 0.99]).T.round(2).to_string())
    print(
        f[y == 1]
        .filter(regex="^(dip5|bright5|balance5|count5|amplitude)")
        .round(2)
        .to_string()
    )
