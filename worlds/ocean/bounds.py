"""Independent verification for a 0.1 mm/s up-or-side flow using mean slip only."""

import csv
from pathlib import Path
from math import sin, cos, pi, hypot, radians
import numpy as np

root = Path(__file__).resolve().parent
with (root / "settling.csv").open() as f:
    speeds = [float(row["sim_mm_s"]) for row in csv.DictReader(f)]
U = 0.1
assert U > max(speeds) > 0
mu = sum(speeds) / len(speeds)


def certain(n, angle, spacing=0.025):
    # Jensen lower bound replacing the empirical distribution by its mean.
    # Azimuth is restricted to half a repeat by reflection symmetry.
    a = radians(angle)
    th = np.radians(np.linspace(0, 90, 1 + int(np.ceil(90 / spacing))))
    ph = np.radians(np.linspace(0, 180 / n, 1 + int(np.ceil(180 / n / spacing))))
    factors = [np.cos(ph + 2 * pi * i / n) * sin(a) for i in range(n)]
    value = np.inf
    for chunk in np.array_split(th, 48):
        s = (U * np.sin(chunk))[:, None]
        z = ((U * np.cos(chunk) - mu) * cos(a))[:, None]
        hits = sum(np.maximum(s * x[None, :] + z, 0) for x in factors) / n
        value = min(value, hits.min())
    return value - U * radians(spacing)


def ceiling(n):
    # Evaluate the even-n cone at one horizontal direction normal to two azimuths.
    assert n % 2 == 0
    horizontal = U * sum(max(0, sin(2 * pi * k / n)) for k in range(n)) / n
    axial = U - mu
    return horizontal * axial / hypot(horizontal, axial)


for odd, angle in [(3, 70.33), (5, 71.21)]:
    val = certain(odd, angle)
    lim = ceiling(odd + 1)
    print(odd, angle, "lower via Jensen + angular continuity:", val, "next even upper:", lim)
    assert val > lim
print("Faster than drift by at least a factor", val / mu, "cone / sphere >=", val * 4 / (U - mu))
print("Effective liters/day at 10 cm^2 for crown and drift:", val * 86.4, mu * 86.4)
