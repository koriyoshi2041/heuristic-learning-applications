"""A parallel cam buffer. Energies and mainshaft torques use J, N m. Geometry uses mm."""

from pathlib import Path
import csv, json
import numpy as np
from scipy.interpolate import BSpline
from scipy.optimize import linprog
import scipy.sparse as sp

root = Path(__file__).resolve().parent
T = 180.0
rad = np.pi / 180
# nominal bench settings. Angle unit is the half-speed main axis (two cam turns per main turn).
K = 4.0
F0 = 60.0
R0 = 85.0
rr = 3.0
W = 0.09
drag = 0.88
lo = 0.66
high = 1.10
# Times are the withdrawal intervals of the two lock bars.
events = [(2, 6), (3, 7), (74, 78), (110, 114), (182, 186), (183, 187), (255, 259), (289, 293)]


def wave(t, start, end, kind=0, delta=0, stretch=1.0):
    width = (end - start) * stretch
    u = np.clip(((t - (start + end) / 2 - delta + 180) % 360 - 180) / width + 0.5, 0, 1)
    if kind == 0:
        v = 6 * u * (1 - u)
    if kind == 1:
        v = (np.pi / 2) * np.sin(np.pi * u)
    if kind == 2:
        v = 30 * (u * (1 - u)) ** 2
    if kind == 3:
        v = np.minimum(np.minimum(u, 1 - u) / 0.24, 1) / 0.76
    if kind == 4:
        v = 12 * u * (1 - u) ** 2
    if kind == 5:
        v = 12 * u * u * (1 - u)
    return v / (width * rad)


def load(t, kind=0, shift=0, w=1.0):
    return sum(W * wave(t, a, b, kind, shift, w) for a, b in events)


def envelope(t, jitter=0.38):
    A = np.stack(
        [
            load(t + half, j, q)
            for half in [0, 180]
            for j in [0, 1, 2, 3]
            for q in np.linspace(-jitter, jitter, 17)
        ]
    )
    # independent extremes for the preload and reference drive resistance
    return lo + 0.74 * A.min(0), high + 1.26 * A.max(0)


def geometry(U, M, D):
    # U in joule measured from minimum allowed spring energy. M=U' and D=U'' w.r.t. main angle, in radians.
    F = (F0**2 + 2 * K * 1000 * U) ** 0.5
    R = R0 + (F - F0) / K
    d = 500 * M / F
    dd = (250 * D - K * d * d) / F
    pressure = np.rad2deg(np.arctan(abs(d) / R))
    curvature = (R * R + 2 * d * d - R * dd) / (R * R + d * d) ** 1.5
    return R, d, dd, pressure, curvature


def dump(path, head, values):
    with (root / path).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(head.split())
        w.writerows(values)


if __name__ == "__main__":
    print("W, max", W, load(np.arange(0.0, 180.0, 0.01)).max())
