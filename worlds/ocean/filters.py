"""Scenario experiment, not observations of an inhabited ocean. python3 filters.py"""

import csv
from pathlib import Path
import numpy as np
from scipy.optimize import linprog, brentq

ROOT = Path(__file__).resolve().parent
RAD = np.pi / 180
EARTH = 9.81
# d in mm, v in mm/s, nu in mm^2/s.
# Converted complete observations in mm and mm/s, with a separate heavy-particle control.
with (ROOT / "earth.csv").open() as stream:
    samples = list(csv.DictReader(stream))
depth, diam, speed = np.array(
    [[float(r[k]) for k in ("depth_m", "diam_mm", "obs_mm_s")] for r in samples]
).T
assert len(speed) == 51
pellet_diameter = 0.63
pellet_speed = 732 / 86.4


def fall(d, v, g=0.12, nu=1.8, nu0=1.2, ballast=1.0, stokes=False):
    """Match gravity-adjusted excess weight to drag, keeping calibrated d and shape fixed."""

    def force(s, nu):
        return nu * s * (1 if stokes else 1 + 0.15 * (s * d / nu) ** 0.687)

    target = force(v, nu0) * g / EARTH * ballast
    lo, hi = v * 0, target / nu
    for _ in range(54):
        mid = (lo + hi) / 2
        less = force(mid, nu) < target
        lo, hi = np.where(less, mid, lo), np.where(less, hi, mid)
    assert np.allclose(force(hi, nu), target)
    return hi


def tilted(w, weights):
    """Weighted mean positive projection in O(log n), using sorted partial sums."""
    order = np.argsort(w)
    w = w[order]
    weights = weights[order] / np.sum(weights)
    a = np.r_[0.0, np.cumsum(weights)]
    b = np.r_[0.0, np.cumsum(weights * w)]

    def mean(x, c):
        # x = projection of current on a fixed panel's inward normal; c = cos(tilt).
        idx = np.searchsorted(w, x / np.where(abs(c) < 1e-15, 1e-15, c))
        return np.where(
            abs(c) < 1e-15,
            np.maximum(x, 0),
            np.where(c > 0, x * a[idx] - c * b[idx], x * (a[-1] - a[idx]) - c * (b[-1] - b[idx])),
        )

    return mean


def score(mean, V, n, tilts, nt, np_, maxangle=90):
    # theta and phi are current inclination and azimuth. Rotational and mirror symmetry.
    theta = (RAD * np.linspace(0, maxangle, nt))[:, None, None]
    phi = np.linspace(0, np.pi / n, np_)[None, :, None]
    alpha = RAD * np.array(tilts)[None, None, :]
    c = np.cos(alpha)
    x = V * np.cos(theta) * c
    y = V * np.sin(theta) * np.sin(alpha)
    values = sum(mean(x + y * np.cos(phi + 2 * np.pi * j / n), c) for j in range(n)) / n
    return values.min((0, 1))


def search(w, q, V, n, maxangle=90):
    mean = tilted(w, q)
    left, right = 0.0, 180.0
    for step, nt, nphi in [(2.0, 31, 9), (0.1, 61, 21), (0.01, 101, 41)]:
        grid = np.arange(left, right + step / 2, step)
        vals = score(mean, V, n, grid, nt, nphi, maxangle)
        best = grid[vals.argmax()]
        left, right = max(0, best - 2 * step), min(180, best + 2 * step)
    return round(best, 3)


def verify(w, q, V, n, alpha, maxangle=90):
    # Continuous lower bound via |v1 - v2| <= V*(|delta inclination|+|delta azimuth|).
    nt, nphi = 451, int(900 / n) + 1
    measured = score(tilted(w, q), V, n, [alpha], nt, nphi, maxangle)[0]
    bound = V * (maxangle * RAD / (nt - 1) + np.pi / n / (nphi - 1)) / 2
    return measured, max(0, measured - bound)


def upper(w, q, V, maxangle=90):
    # Symmetrize over current azimuth, enlarging the maximin feasible set to arbitrary
    # mixtures of rings. Cosine integral E[(a+b cos(phi))_+] over a full circle.
    beta = RAD * np.arange(0.0, 180.001, 0.5)[None, :]
    theta = RAD * np.linspace(0, maxangle, 91)[:, None]
    b = V * np.sin(theta) * np.sin(beta)
    mat = 0
    for s, p in zip(w, q):
        a = (V * np.cos(theta) - s) * np.cos(beta)
        tau = np.arccos(np.clip(-a / np.maximum(b, 1e-20), -1, 1))
        mat = mat + p * (a * tau + b * np.sin(tau)) / np.pi
    # dual certificate applied to the finite set of polar angles in mat
    m = mat.shape[0]
    r = linprog(
        np.r_[np.zeros(m), 1.0],
        A_ub=np.c_[mat.T, -np.ones(mat.shape[1])],
        b_ub=np.zeros(mat.shape[1]),
        A_eq=[np.r_[np.ones(m), 0.0]],
        b_eq=[1.0],
        method="highs",
    )
    assert r.success
    prob = np.maximum(r.x[:-1], 0)
    # Approximate any panel normal by interpolating adjacent grid normals. The positive
    # part is convex, and normal interpolation error at most step^2/8 (in radians).
    return (prob @ mat).max() / prob.sum() + (V + w @ q) * (0.5 * RAD) ** 2 / 8 + 1e-12


def report(name, w, V, n=5, weight=None, maxangle=90):
    q = np.ones(len(w)) if weight is None else weight
    q = q / q.sum()
    a = search(w, q, V, n, maxangle)
    est, lower = verify(w, q, V, n, a, maxangle)
    cap = upper(w, q, V, maxangle)
    assert lower <= cap + 1e-9
    # Upward opening: worst is vertical flow. Downward opening: worst is at maxangle.
    # A uniform sphere of facets catches 1/4 on average, worst for vertical flow.
    metrics = dict(
        name=name,
        faces=n,
        angle_range_deg=maxangle,
        flow_mm_s=V,
        tilt_deg=a,
        crown_est=est,
        crown_lower=lower,
        any_fixed_upper=cap,
        fixed_up=np.maximum(w - V, 0) @ q,
        fixed_down=np.maximum(V * np.cos(RAD * maxangle) - w, 0) @ q,
        sphere=abs(V - w) @ q / 4,
        drift_up=w @ q,
        ideal_turning_upper=abs(V - w) @ q,
        vertical_down=np.maximum(V - w, 0) @ q,
    )
    print(
        name,
        n,
        V,
        "tilt",
        a,
        "lo/est/cap/sphere/drift",
        " ".join(
            f"{metrics[k]:.6g}"
            for k in ["crown_lower", "crown_est", "any_fixed_upper", "sphere", "drift_up"]
        ),
        flush=True,
    )
    return metrics


def write(filename, data):
    with (ROOT / filename).open("w", encoding="utf8", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(data[0]))
        out.writeheader()
        out.writerows(data)


if __name__ == "__main__":
    assert np.allclose(fall(diam, speed, g=EARTH, nu=1.2), speed)
    ref = fall(diam, speed)
    heavy = fall(np.array([pellet_diameter]), np.array([pellet_speed]))
    print("settling mm/s: min, median, max", np.quantile(ref, [0, 0.5, 1]), "ballasted", heavy)
    write(
        "settling.csv",
        [
            dict(depth_m=z, diam_mm=d, obs_mm_s=v, sim_mm_s=s)
            for z, d, v, s in zip(depth, diam, speed, ref)
        ],
    )
    rows = [report("Enceladus", ref, 0.1, n) for n in [1, 2, 3, 4, 5, 6, 8, 12, 24]]
    for name, w in [
        ("Enceladus", ref),
        ("Earth_control", fall(diam, speed, g=EARTH)),
        ("ballasted", heavy),
    ]:
        for V in [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 3.0]:
            if name == "Enceladus" and V == 0.1:
                continue
            rows.append(report(name, w, V))
    for name, options in [
        ("Stokes", dict(stokes=True)),
        ("same_viscosity", dict(nu=1.2)),
        ("cold_source", dict(nu0=1.8)),
        ("tenfold_excess", dict(ballast=10.0)),
        ("low_g", dict(g=0.11)),
        ("high_g", dict(g=0.13)),
    ]:
        rows.append(report(name, fall(diam, speed, **options), 0.1))
    for z in np.unique(depth):
        rows.append(report("profile_" + str(int(z)), ref[depth == z], 0.1))
    rows.append(report("area_weighted", ref, 0.1, weight=diam**2))
    rows.append(report("volume_weighted", ref, 0.1, weight=diam**3))
    for angle in [15, 45, 75, 120, 180]:
        rows.append(report("cone_" + str(angle), ref, 0.1, maxangle=angle))
    write("results.csv", rows)
    # Exact tie between an upright drifter and a down-facing anchored mouth in vertical upflow.
    for name, w in [("snow", ref), ("ballasted", heavy), ("Earth", fall(diam, speed, g=EARTH))]:
        critical = brentq(lambda V: np.maximum(V - w, 0).mean() - w.mean(), 0, 2 * w.max() + 1e-7)
        print(name, "vertical threshold", critical, flush=True)
