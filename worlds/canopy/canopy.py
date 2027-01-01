"""Light interception in a periodic array of equal, opaque, two-sided ribbons.
Run with Python 3.10+ and NumPy. Angles measured counterclockwise in degrees.
"""

import csv
from pathlib import Path
import numpy as np

HOME = Path(__file__).resolve().parent


def sin(a):
    return np.sin(np.deg2rad(a))


def asin(a):
    return np.rad2deg(np.arcsin(a))


def f(a):
    return a / (1 + a)


def save(name, rows):
    with (HOME / name).open("w", encoding="utf-8", newline="") as out:
        w = csv.DictWriter(out, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


alpha = 15.0
ratio = 0.75
c = sin(alpha) / ratio
opt = asin(c) - alpha
face = 90.0 - alpha


def fork(q):
    b = 1.0 - 2 * c
    z = (np.sqrt((1.0 + q * b) * (1.0 + q)) - 1) / q
    return -alpha - asin(z)


def project(theta, beta):
    # Signed projections of left and right tips. Length unit is a whole ribbon.
    return 0.5 * sin(theta + beta) * np.array([-1.0, 1.0])


def direct(theta, resident):
    # Exact illuminated fraction in every strip of each wing for direct illumination.
    # The resident is flat and its projected width is >= c, so the upwind
    # neighbours cover a half-line. The left wing is in front of the right.
    bound = 0.5 * abs(sin(resident + alpha)) - c
    assert bound >= -c / 2 - 1e-12
    tips = project(theta, alpha)
    lim = np.column_stack([np.full(len(theta), bound), np.maximum(bound, tips[:, 0])])

    # Front wing shadows the rear on [min(0,tip),max(0,tip)]. When bound < 0
    # and the front tip is positive, [bound,0] stays exposed on a reversed rear.
    def positive(x):
        return np.maximum(x, 0.0)

    lo, hi = np.minimum(tips, 0.0), np.maximum(tips, 0.0)
    width = positive(hi - np.maximum(lo, bound))
    width[:, 1] -= positive(
        np.minimum(hi[:, 1], hi[:, 0]) - np.maximum(np.maximum(lo[:, 1], lo[:, 0]), bound)
    )
    return np.clip(width / np.maximum(1e-14, abs(tips)), 0.0, 1.0), 2 * abs(tips)


def diffuse(theta, resident, n, nd):
    # Isotropic sky in 3D. Integration parallel to the infinite ribbons
    # leaves a 1/2 * |sin(theta+beta)| d beta weight in the cross-section.
    u = (np.arange(n) + 0.5) / n
    light = np.zeros((*theta.shape, n))
    for beta in (np.arange(nd) + 0.5) * 180.0 / nd:
        front = int(beta > 90.0)
        back = 1 - front
        tips = project(theta, beta)
        p = tips[:, :, None] * u
        d = sin(beta) / ratio * (2 * front - 1)
        k = np.maximum(1.0, np.rint(p / d))
        visible = abs(p - k * d) > 0.5 * abs(sin(resident + beta))
        visible[:, back, :] &= (p[:, back, :] < np.minimum(0, tips[:, front, None])) | (
            p[:, back, :] > np.maximum(0, tips[:, front, None])
        )
        light += visible * abs(tips[:, :, None])
    return light * np.pi / nd


def evaluate(theta, resident, flux, scatter, n, nd):
    a, s = direct(theta, resident)
    sky = diffuse(theta, resident, n, nd)
    # Visible direct interval may be internal for a folded blade. Recover its
    # exact length in each bin by clipping the two projected subintervals.
    tips = project(theta, alpha)
    bound = 0.5 * abs(sin(resident + alpha)) - c
    edges = tips[:, :, None] * np.linspace(0.0, 1.0, n + 1)
    lo = np.minimum(edges[:, :, 1:], edges[:, :, :-1])
    hi = np.maximum(edges[:, :, 1:], edges[:, :, :-1])
    frac = np.maximum(0.0, hi - np.maximum(lo, bound))
    frac[:, 1] -= np.maximum(
        0.0,
        np.minimum(hi[:, 1], np.maximum(tips[:, 0, None], 0.0))
        - np.maximum(np.maximum(lo[:, 1], np.minimum(tips[:, 0, None], 0.0)), bound),
    )
    frac = np.clip(frac * n / np.maximum(1e-14, abs(tips[:, :, None])), 0.0, 1.0)
    frac = np.where(abs(tips[:, :, None]) < 1e-12, 0.0, frac)
    assert np.max(abs((frac.mean(axis=-1) - a) * s)) < 1e-11
    for q in flux:
        for eta in scatter:
            base = q * eta * sin(alpha) * sky
            bright = base + q * (1 - eta) * s[:, :, None]
            gain = (frac * f(bright) + (1 - frac) * f(base)).mean(axis=(1, 2))
            yield q, eta, gain


def scan(step=4, n=40, nd=120):
    grid = np.unique(
        np.round(
            np.r_[np.arange(-90.0, 90.001, step), 90.0, opt, face, fork(4.0), fork(1.0), 0.0], 10
        )
    )
    theta = np.stack(np.meshgrid(grid, grid), axis=-1).reshape(-1, 2)
    straight = theta[:, 0] == theta[:, 1]
    rows = []
    for resident in (opt, face):
        origin = np.argmin(abs(theta - resident).sum(axis=1))
        for q, eta, g in evaluate(theta, resident, (1.0, 4.0), (0.0, 0.2, 0.5, 0.8, 1.0), n, nd):
            # Greedy update of one wing at a time from the resident.
            r = origin
            for _ in range(20):
                j = np.argmax(np.where(np.any(theta == theta[r], axis=1), g, -1.0))
                if g[j] <= g[r] + 1e-12:
                    break
                r = j
            for rule, j in [
                ("resident", origin),
                ("straight", np.argmax(np.where(straight, g, -1.0))),
                ("greedy", r),
                ("joint", g.argmax()),
            ]:
                rows.append(
                    dict(
                        resident_deg=resident,
                        q=q,
                        diffuse_horizontal_fraction=eta,
                        rule=rule,
                        left_deg=theta[j, 0],
                        right_deg=theta[j, 1],
                        gain=g[j],
                        relative_change=g[j] / g[origin] - 1.0,
                    )
                )
            if eta == 0.0 and q == 4.0:
                assert abs(g[origin] - (f(q * c) if resident == opt else c * f(q))) < 1e-10
                assert abs(np.max(g[straight]) - g[origin]) < 1e-10
                assert (
                    abs(
                        g.max()
                        - (0.5 * (f(q * c) + f(q)) if resident == opt else 0.33078202072770857)
                    )
                    < 1e-9
                )
    return rows


def verify():
    # Compare projected clipping against independent explicit ray/segment
    # intersection on a fine set of equally spaced sampling points.
    rng = np.random.default_rng(42)
    pts = 8192
    for r in (opt, face):
        for pair in rng.uniform(-89.0, 89.0, (15, 2)):
            a, _ = direct(pair[None, :], r)
            for side, t in enumerate(pair):
                u = (np.arange(pts) + 0.5) / pts * 0.5 * (2 * side - 1)
                x, z = u * sin(90.0 - t), u * sin(t)
                ok = np.ones(pts, dtype=bool)
                for offset, angle, lower, upper in [
                    (-k / ratio, r, -0.5, 0.5) for k in range(1, 6)
                ] + [(0.0, pair[1 - side], -0.5 * side, 0.5 * (1 - side))]:
                    # v is the position on the obstructing ribbon.
                    v = ((x - offset) * sin(alpha) + z * sin(90.0 - alpha)) / sin(angle + alpha)
                    ok &= ~((v > lower) & (v < upper) & (offset + v * sin(90.0 - angle) < x))
                assert abs(ok.mean() - a[0, side]) < 2 / pts


if __name__ == "__main__":
    verify()
    save("scan.csv", scan())
    save("refined.csv", scan(step=2, n=72, nd=240))
    rows = []
    for h in [5.0, 10.0, 15.0, 20.0, 30.0, 45.0, 60.0]:
        for length in [0.2, 0.5, 0.75, 0.95]:
            for q in [0.1, 1.0, 4.0, 10.0]:
                z = min(1.0, sin(h) / length)
                rows.append(
                    dict(
                        altitude=h,
                        length_over_spacing=length,
                        q=q,
                        optimum_deg=asin(z) - h,
                        face_deg=90.0 - h,
                        exposed_face=z,
                        optimum=f(z * q),
                        face=z * f(q),
                        ratio=f(z * q) / (z * f(q)),
                    )
                )
    save("sensitivity.csv", rows)
    print("Ray checks and analytical checks passed.")
