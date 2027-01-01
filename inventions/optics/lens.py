"""Vector Snell trace, in mm. All angles measured in air at infinity."""

import csv, os

for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[k] = "1"
import numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from functools import lru_cache

root = Path(__file__).resolve().parent
with open(root / "glass.csv") as f:
    rr = csv.reader(f)
    next(rr)
    G = {a: np.array(v, float) for a, *v in rr}
AC = ("N-BK7", "SF5")
radii = np.array([62.75, -45.71, -128.23])
APO = ("N-FK58", "N-LAF34")
D = 587.5618
FDC = (486.1327, D, 656.2725)
SPECTRUM = (435.8343, *FDC, 700.0)
FIELDS = (0.0, 1.4, 2.0)
H = 100 / 4.4 / 2
T = (4.0, 2.5)


def n(name, w):
    B, C = G[name][2:].reshape(3, 2).T
    u = (np.asarray(w)[..., None] * 1e-3) ** 2
    return np.sqrt(1 + (B * u / (u - C)).sum(-1))


def parax(c, glass, t=T, w=D):
    p = 0
    h = 1
    m = 1
    for i, idx in enumerate([n(g, w) for g in glass] + [1]):
        p += h * (idx - m) * c[i]
        m = idx
        if i < 2:
            h -= p * t[i] / m
    return 1 / p, h / p


EFL = parax(1 / radii, AC)[0]


@lru_cache(None)
def config(glass):
    a, b = [n(g, D) for g in glass]
    return a, b


def complete(u, glass, t=T):
    a, b = config(glass)
    x, y = u / 100
    s = x * (a - 1)
    p = s + (1 - s * t[0] / a) * y * (b - a)
    z = (1 / EFL - p) / ((1 - b) * (1 - s * t[0] / a - p * t[1] / b))
    return np.array([x, y, z])


def edge(c, t=T, r=12.7):
    sag = c * r * r / (1 + np.sqrt(1 - (c * r) ** 2))
    return t + np.diff(sag)


@lru_cache(None)
def bundle(glass, w=SPECTRUM, angles=FIELDS, nr=3, na=8, r=H):
    # Gauss-Legendre quadrature in area. Half pupil suffices by y-reflection.
    x, wt = np.polynomial.legendre.leggauss(nr)
    az = (np.arange(na) + 0.5) * np.pi / na
    rad = np.sqrt((x[:, None] + 1) / 2) * r
    x, y = (rad * np.cos(az)).ravel(), (rad * np.sin(az)).ravel()
    a = np.deg2rad(angles)[:, None, None]
    ns = [1, *[n(g, w)[:, None] for g in glass], 1]
    return (
        x,
        y,
        np.sin(a),
        np.cos(a),
        [i / j for i, j in zip(ns, ns[1:])],
        np.repeat(wt / 2, na) / (na * len(w) * len(angles)),
    )


def trace(c, t, B, check=False):
    x, y, a, d, ratios, weights = B
    z = b = 0.0
    for k, v, m in zip(c, (0, t[0], sum(t)), ratios):
        # Solve k |p+sd|^2 - 2 (p_z + sd_z) = 0 stably at each sphere.
        z = z - v
        u = d - k * (x * a + y * b + z * d)
        q = k * (x * x + y * y + z * z) - 2 * z
        co = np.sqrt(u * u - k * q)
        path = q / (u + co)
        x = x + path * a
        y = y + path * b
        z = z + path * d
        if check and (np.max(x * x + y * y) > 12.7**2 or np.min(d) < 0.5):
            raise ValueError("vignetting")
        # normal points in the forward direction
        delta = np.sqrt(1 - m * m * (1 - co * co)) - m * co
        a = m * a - delta * k * x
        b = m * b - delta * k * y
        d = m * d + delta * (1 - k * z)
        z = z + v
    a = a / d
    b = b / d
    x = x - a * (z - sum(t))
    y = y - b * (z - sum(t))
    return x, y, a, b


def score(c, t, B, focus=None, raw=False, check=False):
    x, y, a, b = trace(c, t, B, check)
    w = B[-1]
    center = w / w.sum() / x.shape[1]
    # One centroid per field shared by all wavelengths. Only one plane of focus.
    x = x - (x * center).sum((1, 2), keepdims=True)
    a = a - (a * center).sum((1, 2), keepdims=True)
    if focus is None:
        focus = -np.sum((a * x + b * y) * w) / np.sum((a * a + b * b) * w)
    u = (x + focus * a) * 1000
    v = (y + focus * b) * 1000
    if raw:
        return focus, u, v
    return (np.array((u, v)) * np.sqrt(w)).ravel()


def stats(c, glass, t=T, w=SPECTRUM, angles=FIELDS, r=H, focus=None, nr=8, na=32):
    B = bundle(glass, tuple(w), tuple(angles), nr, na, r)
    f, u, v = score(c, t, B, focus, True, True)
    s = np.sum((u * u + v * v) * B[-1], axis=2) * len(angles) * len(w)
    return f, np.sqrt(s.mean()), np.sqrt(s)


def optimize(glass, start, angles=FIELDS, w=SPECTRUM, t=T, nr=3, na=6):
    B = bundle(glass, tuple(w), tuple(angles), nr, na)

    def obj(u):
        c = complete(u, glass, t)
        return np.r_[score(c, t, B), 1000 * np.minimum(edge(c, t) - 0.75, 0)]

    rs = least_squares(obj, start, bounds=(-4.5, 4.5), max_nfev=60)
    return complete(rs.x, glass, t)


if __name__ == "__main__":
    for glass, c, t in [
        (AC, 1 / radii, T),
        (AC, optimize(AC, 100 / radii[:2]), T),
        (APO, 1 / np.array([34.4, -46.6, -227.3]), (6.0, 3.0)),
        (APO, optimize(APO, np.array([2.9, -2.2])), T),
    ]:
        print(glass, 1 / c, t, "edge", edge(c, t), "efl,bfl", parax(c, glass, t))
        f, s, u = stats(c, glass, t)
        print("focus", f, "RMS um", s, "by field", np.sqrt((u * u).mean(1)))
        print(u)
