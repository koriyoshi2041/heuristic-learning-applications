"""Two disk cams and an indexed lift flag. Units mm and radians, y pointing up."""

import numpy as np, json, csv
from pathlib import Path
from scipy.ndimage import gaussian_filter1d as gauss
from scipy.spatial import cKDTree

N = 1440
R = 4.0
BASE = 90.0
TAU = 2 * np.pi
LETTERS = "ABCDEFGHIJKLMNOQPRSTUVWXYZ"


def targets():
    data = np.load("sources/reference.npz", allow_pickle=False)["targets"]
    for l, p in zip(LETTERS, data):
        yield l, (p - (p.max(0) + p.min(0)) / 2) * 40 / np.ptp(p, axis=0).max()


def clock(q, n, mode):
    # Breaks over 3 mm are blank travel. Retain them in the motion calculation.
    p = q[np.linalg.norm(q - np.roll(q, 1, axis=0), axis=1) > 1e-8]
    v = np.roll(p, -1, axis=0) - p
    span = np.linalg.norm(v, axis=1)
    pos = np.r_[0.0, np.cumsum(span)]
    total = pos[-1]
    ds = total / n
    s = np.arange(n) * ds

    def interp(s):
        j = np.minimum(len(span) - 1, np.searchsorted(pos, s, side="right") - 1)
        return p[j] + (s - pos[j])[:, None] * (v[j] / span[j, None]), (span[j] < 3)

    if mode == "slow":
        # Allocate extra time near changes in the unit tangent. Avoid solving for the dial angle at run time.
        u = v / span[:, None]
        strength = np.linalg.norm(u - np.roll(u, 1, axis=0), axis=1)
        a = np.zeros(n)
        np.add.at(a, np.rint(pos[:-1] / ds).astype(int) % n, np.maximum(strength - 0.075, 0))
        raw = gauss(a, 0.85 / ds, mode="wrap") / ds
        # Cap additional time for high-perimeter letters.
        w = 1 + np.minimum(2.0, raw * 2.4)
        s = np.interp(np.arange(n) * w.mean(), np.r_[0, np.cumsum(w)], np.arange(n + 1) * ds)
    return interp(s)


def envelope(pitch):
    # Sample roller centres at 8x density. Take innermost circle intersections for each material ray.
    n = len(pitch)
    sam = n // N
    r = pitch[::sam] - R
    for j in range(1, int(np.ceil(np.arcsin(R / pitch.min()) * n / TAU)) + 1):
        b = j * TAU / n
        for k in [-j, j]:
            a = np.roll(pitch, k, axis=0)[::sam]
            v = R * R - (a * np.sin(b)) ** 2
            r = np.minimum(r, np.where(v >= 0, a * np.cos(b) - np.sqrt(np.maximum(0, v)), np.inf))
    return r


def contact(r, mult=1, rho=R, offset=0.0):
    # Exact radial intersection of each polygon edge swept by a circular roller.
    # Vertices give arcs. The outer segment offset gives the straight part of a capsule.
    q = np.arange(N * mult) / mult + offset
    idx = np.floor(q).astype(int)
    d = TAU / N
    hi = np.zeros((len(q), 2))
    limit = int(np.ceil(np.arcsin(rho / (r.min() * np.cos(d / 2))) / d)) + 2
    for j in range(-limit, limit + 1):
        k = idx + j
        # Symmetric angle convention: material angles on disk are negative.
        a = ((k - q) * d)[:, None]
        s = r[k % N]
        t = r[(k + 1) % N]
        x = s * np.cos(a)
        y = s * np.sin(a)
        dx = t * np.cos(a + d) - x
        dy = t * np.sin(a + d) - y
        mask = abs(y) <= rho
        arc = x + np.sqrt(np.maximum(0, rho * rho - y * y))
        hi = np.maximum(hi, np.where(mask, arc, 0))
        length = np.hypot(dx, dy)
        u = (rho * dx / length - y) / np.where(abs(dy) < 1e-12, 1e-12, dy)
        edge = x + u * dx + rho * dy / length
        hi = np.maximum(hi, np.where((u >= 0) & (u <= 1) & (dy > 0), edge, 0))
    return hi - BASE


def metrics(p, y, down):
    D = np.linalg.norm(y - p, axis=1)[down]
    angle = np.degrees(
        np.arctan2(
            np.abs(np.roll(y, -1, axis=0) - np.roll(y, 1, axis=0)) / (2 * TAU / len(p)), y + BASE
        )
    ).max()
    return dict(rms=float(np.sqrt(np.mean(D**2))), peak=float(D.max()), angle=float(angle))


def build(q, variant):
    p, down = clock(q, N * 8, "slow" if variant in ["slow", "new"] else "linear")
    if variant in ("base", "slow"):
        r = BASE + p[::8] - R
    else:
        sm = gauss(p, 1.9 * 8, axis=0, mode="wrap")
        r = envelope(sm + BASE)
    return np.round(r, 5), p[::8], down[::8]


def main():
    pack = {}
    rows = []
    samples = []
    for l, q in targets():
        pack[l] = {"target": q.round(5).tolist()}
        for key in ["base", "slow", "roll", "new"]:
            r, p, down = build(q, key)
            y = contact(r)
            data = metrics(p, y, down)
            rows.append(
                [l, key, data["rms"], data["peak"], data["angle"], down.sum(), r.min(), r.max()]
            )
            if key in ("base", "new"):
                pack[l][key] = dict(
                    r=r.tolist(), xy=y.round(5).tolist(), down=down.astype(int).tolist(), **data
                )
            if l in "ABESW":
                print(l, key, *[round(x, 5) for x in data.values()])
    Path("letters.json").write_text(json.dumps(pack, separators=(",", ":")))
    with open("measurements.csv", "w") as f:
        w = csv.writer(f)
        w.writerow("letter design rms_mm peak_mm max_angle_deg samples inner_mm outer_mm".split())
        w.writerows(rows)
    for k in ["base", "slow", "roll", "new"]:
        m = np.array([r[2:5] for r in rows if r[1] == k])
        print(k, "mean/rms_peak/max", m.mean(0), m.max(0))


if __name__ == "__main__":
    main()
