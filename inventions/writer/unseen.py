"""Deterministic out-of-alphabet prototypes. No tuning of machine.py."""

import os

for key in ("VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
from pathlib import Path
import csv
import numpy as np
import machine as cam

ROOT = Path(__file__).resolve().parent
LIMIT = 30.0  # Screen, degrees. Not a structural or safety standard.
DESIGNS = ("base", "roll", "new")


def examples():
    # Complex coordinates are scaled once, with no rotation search.
    t = np.linspace(0, 2 * np.pi, 2048, endpoint=False)
    for y in (0.95, 0.8, 0.5, 0.25, 0.1, 0.03):
        yield "ellipse", str(y), True, np.cos(t) + 1j * y * np.sin(t)
    for a, b in [(1, 2), (2, 3), (3, 4), (4, 5), (5, 7), (7, 9), (9, 10), (11, 13)]:
        yield "lissajous", f"{a}x{b}", True, np.sin(a * t) + 1j * np.sin(b * t)
    for n in (3, 4, 5, 6, 8, 12):
        yield "polygon", str(n), True, np.exp(1j * (np.arange(n) + 0.5) * 2 * np.pi / n)
    for n in (4, 5, 7, 9, 12, 16):
        for inner in (0.35, 0.70):
            z = np.exp(1j * np.arange(2 * n) * np.pi / n)
            z[1::2] *= inner
            yield "star", f"{n}x{inner}", True, z
    for n in (1, 2, 3, 4, 5, 7, 10, 14):
        r = np.linspace(0.0, 1.0, 4097)
        yield "spiral", str(n), False, r * np.exp(2j * np.pi * n * r)
    for n in (2, 3, 4, 5, 6, 7, 8, 10, 12, 16):
        yield "zigzag", str(n), False, np.linspace(-1, 1, n + 1) + 1j * (-1.0) ** np.arange(n + 1)
    for n in (1, 2, 3, 4, 5, 6, 8, 10):
        yield "retrace", str(n), True, np.tile([-1.0 + 0j, 1.0 + 0j], n)
    # Same two endpoints as retrace but no ink on the straight return path.
    yield "oneway", "1", False, np.array([-1.0 + 0j, 1.0 + 0j])
    for n in (1, 2, 3, 4, 5, 6, 8):
        yield "circles", str(n), True, np.tile(np.exp(1j * t), n)


def target(z, closed):
    p = np.column_stack([z.real, z.imag])
    p = (p - 0.5 * (p.max(0) + p.min(0))) * 40 / np.ptp(p, axis=0).max()
    if closed:
        p = np.vstack([p, p[0]])
    # Preserve corners exactly. No internal step can trigger the pen lift.
    d = np.linalg.norm(np.diff(p, axis=0), axis=1)
    n = np.maximum(1, np.ceil(d / 0.5).astype(int))
    s = np.repeat(np.arange(len(d)), n)
    w = (np.arange(len(s)) - np.repeat(np.cumsum(n) - n, n)) / n[s]
    q = p[s] + (p[s + 1] - p[s]) * w[:, None]
    if not closed:
        q = np.vstack([q, p[-1]])
        assert np.linalg.norm(q[0] - q[-1]) > 3.0
    assert np.max(np.linalg.norm(np.diff(q, axis=0), axis=1)) < 0.501
    return q


def check(family, label, closed, q, key):
    r, _, _ = cam.build(q, key)
    goal, ink = cam.clock(q, cam.N * 8, "slow" if key == "new" else "linear")
    # Four positions strictly between successive disk radii.
    y = cam.contact(r, 4, cam.R, 0.125)
    down = ink[1::2]
    assert bool(down.all()) == closed
    m = cam.metrics(goal[1::2], y, down)
    dz = np.abs(np.roll(y, -1, axis=0) - np.roll(y, 1, axis=0)) * len(y) / (2 * cam.TAU)
    a = np.degrees(np.arctan2(dz, y + cam.BASE))
    i, j = np.unravel_index(a.argmax(), a.shape)
    assert abs(m["angle"] - a[i, j]) < 1e-9
    dist = np.linalg.norm(np.roll(q, -1, axis=0) - q, axis=1)
    return dict(
        family=family,
        case=label,
        closed=int(closed),
        design=key,
        total_mm=dist.sum(),
        ink_mm=dist[dist < 3].sum(),
        rms_mm=m["rms"],
        peak_mm=m["peak"],
        angle_deg=m["angle"],
        axis="XY"[j],
        angle_at_deg=(i + 0.5) * 360 / len(y),
        peak_angle_pen_down=int(down[i]),
        over30_fraction=np.mean(a.max(1) > LIMIT),
        ink_max_deg=a[down].max(),
        return_max_deg=a[~down].max() if (~down).any() else "",
    )


def main():
    rows = []
    for family, label, closed, z in examples():
        q = target(z, closed)
        for key in DESIGNS:
            rows.append(check(family, label, closed, q, key))
    with (ROOT / "unseen.csv").open("w") as fp:
        writer = csv.DictWriter(fp, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    for family in ["all"] + sorted(set(r["family"] for r in rows)):
        rr = [r for r in rows if family == "all" or r["family"] == family]
        print(family, len(rr) // 3)
        for key in DESIGNS:
            v = np.array(
                [
                    [r[k] for k in ("rms_mm", "peak_mm", "angle_deg")]
                    for r in rr
                    if r["design"] == key
                ]
            )
            print(
                key,
                *[
                    round(float(x), 5)
                    for x in (v[:, 0].mean(), np.median(v[:, 0]), v[:, 1].max(), v[:, 2].max())
                ],
                int((v[:, 2] > LIMIT).sum()),
            )


if __name__ == "__main__":
    main()
