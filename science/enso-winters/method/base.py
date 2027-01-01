from pathlib import Path
from scipy.io import netcdf_file
from functools import lru_cache
import numpy as np
import pandas as pd

D = Path("../century/data")


def labels(name):
    with netcdf_file(next(D.glob(name + ".label*.nc")), mmap=False) as f:
        return f.variables["pr"].data[:, :, 0, 0].astype(float)


def field(name):
    if name == "CMIP5":
        z = np.load(D / "CMIP5_compact.npz")
        assert np.array_equal(z["lon"], np.arange(0, 360, 5)) and np.array_equal(
            z["lat"], np.arange(-55, 61, 5)
        )
        return np.stack([z["sst1"], z["t300"]], axis=2)
    with netcdf_file(next(D.glob(name + ".input*.nc")), mmap=False) as f:
        v = np.stack([f.variables[k].data for k in ["sst", "t300"]], axis=2)
        assert np.array_equal(f.variables["lon"].data, np.arange(0, 360, 5))
        assert np.array_equal(f.variables["lat"].data, np.arange(-55, 61, 5))
        assert (v[1:, :24] == v[:-1, 12:]).all()
        return np.concatenate([v[:, :12].reshape(-1, 2, 24, 72), v[-1, 12:]])[
            None
        ].astype("f4")


def corr(x, y, axis=0):
    x = x - x.mean(axis, keepdims=True)
    y = y - y.mean(axis, keepdims=True)
    return (x * y).sum(axis) / np.sqrt((x * x).sum(axis) * (y * y).sum(axis)).clip(
        1e-12
    )


def metrics(p, y):
    c = corr(p, y)
    return np.array([c[-1], c.mean(), corr(p.ravel(), y.ravel())])


def evaluate(out, truth, start=1984):
    scores = []
    for k, p in out.items():
        for yr in [1984, 2001, 2002]:
            t = slice(yr - 1982, None)
            scores.append([k, yr, *metrics(p[t], truth[t])])
    return pd.DataFrame(scores, columns=["model", "start", "DJF", "season12", "pooled"])


def cut(x, lead=18):
    n, T = x.shape[:2]
    m = np.arange(T // 12 - 2)[:, None] * 12 + np.arange(12)[None, :] + 25 - lead
    assert m[0, -1] == 36 - lead
    return x[:, m[..., None] + np.arange(-2, 1)]


def block(x, s, n, w, e):
    return x[..., (s + 55) // 5 : (n + 55) // 5 + 1, w // 5 : e // 5 + 1].mean(
        axis=(-2, -1)
    )


def regions(x):
    # (models, months, 2, 24,72). Boundaries inclusive on 5-degree grid.
    p = [
        (-5, 5, 125, 160),
        (-5, 5, 165, 190),
        (-5, 5, 195, 230),
        (-5, 5, 235, 275),
        (10, 15, 125, 155),
        (10, 15, 160, 190),
        (10, 15, 195, 225),
        (10, 15, 230, 260),
        (-15, -10, 145, 175),
        (-15, -10, 180, 205),
        (-15, -10, 210, 240),
        (-15, -10, 245, 275),
        (-10, 10, 45, 75),
        (-10, 0, 80, 100),
        (-25, -15, 45, 100),
        (-5, 5, 330, 355),
        (5, 20, 300, 340),
        (-25, -10, 315, 355),
        (20, 35, 160, 220),
        (20, 35, 225, 255),
        (-30, -20, 170, 215),
        (-30, -20, 220, 270),
        (35, 45, 160, 200),
        (35, 45, 205, 235),
    ]
    return np.stack([block(x, *b) for b in p], axis=-1)


if __name__ == "__main__":
    for name in ["SODA", "GODAS", "CMIP5"]:
        a = field(name)
        r = regions(a)
        b = cut(r)
        y = labels(name).reshape(*b.shape[:3])
        print(name, a.shape, b.shape, y.shape, np.min(a), np.max(a))
        np.savez_compressed(name + ".npz", x=r, y=y)
