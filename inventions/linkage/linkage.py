"""Hoeken four-bar design and independent checks. Lengths in mm, angles in radians."""

import os

for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"
import csv, math
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parent
NORTON = {
    20: (2.975, 3.963),
    40: (2.950, 3.925),
    60: (2.900, 3.850),
    80: (2.825, 3.738),
    100: (2.725, 3.588),
    120: (2.625, 3.438),
    140: (2.500, 3.250),
    160: (2.350, 3.025),
    180: (2.200, 2.800),
}


def design(beta):
    c = math.cos(math.radians(beta / 2))
    g = (4 + c + math.sqrt((4 + c) ** 2 - 9)) / 3
    return g, (3 * g - 1) / 2


def ideal(angle, g, r):
    c, s = np.cos(angle), np.sin(angle)
    q = g * g + 1 + 2 * g * c
    z = np.sqrt(4 * r * r / q - 1)
    return g - s * z, (g + c) * z, c * z + 4 * g * r * r * s * s / q**2 / z


def dimensions(g, r, beta=120):
    a = math.radians(beta / 2)
    x, _, _ = ideal(np.array([-a, a]), g, r)
    return 100 * np.array([g, 1, r, r, r]) / (x[0] - x[1])  # OD, OA, AB, DB, BP


def circles(angle, parts):
    """Intersection of independent circles; also works when AB, DB and BP differ."""
    ground, crank, ab, db, bp = np.moveaxis(parts, -1, 0)[..., None]
    assert np.all(ground - crank > abs(ab - db)) and np.all(ground + crank < ab + db)
    ax = -crank * np.cos(angle)
    ay = -crank * np.sin(angle)
    dx = ground - ax
    dy = -ay
    q = dx**2 + dy**2
    u = (q + ab**2 - db**2) / (2 * q)
    v = np.sqrt(ab**2 / q - u**2)
    bx = ax + u * dx - v * dy
    by = ay + u * dy + v * dx
    px = bx + (bx - ax) * bp / ab
    py = by + (by - ay) * bp / ab
    return px, py


def peak(beta, g, r):
    """Stationary points of y^2 and the two ends of the half interval."""
    c = math.cos(math.radians(beta / 2))
    # In t=g+cos(a): Q^2/(2t) d(y²)/dt = 4r²(gt-D)-Q², D=g²−1
    D = g * g - 1
    roots = np.roots([4 * g * g, -4 * g * (D + r * r), D * D + 4 * r * r * D])
    cosines = [1, c] + [
        float(t.real - g) for t in roots if abs(t.imag) < 1e-12 and c < t.real - g < 1
    ]
    a = np.sort(np.arccos(cosines))
    x, y, _ = ideal(a, g, r)
    return np.ptp(y) * 1e5 / (2 * (g - x[-1])), np.degrees(a), (y - y[0]) * 1e5 / (2 * (g - x[-1]))


def save(file, columns, rows):
    with (BASE / file).open("w", encoding="utf8", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(columns.split())
        w.writerows(rows)


def survey():
    rows = []
    extrema = []
    trajectory = []
    for beta, table in NORTON.items():
        a = math.radians(beta / 2)
        for name, (g, r) in [("Norton", table), ("formula", design(beta))]:
            parts = dimensions(g, r, beta)
            angles = np.linspace(-a, a, 24001)
            x, y, v = ideal(angles, g, r)
            x2, y2 = circles(angles, parts)
            assert np.allclose((x2, y2), np.array((x, y)) * parts[1], atol=1e-9, rtol=0)
            assert np.min(v) > 0
            span, aa, yy = peak(beta, g, r)
            assert abs(np.ptp(y2) * 1e3 - span) < 1e-4
            ripple = 100 * np.ptp(v) * parts[1] * 2 * a / 100
            rows.append([beta, name, g, r, *parts, span, ripple])
            for angle, offset in zip(aa, yy):
                extrema.append([beta, name, angle, offset])
            if beta == 120:
                for u, x0, y0, v0 in zip(angles[::20], x2[::20], y2[::20], v[::20]):
                    trajectory.append([name, 180 + np.degrees(u), x0, y0, parts[1] * v0])
            print(beta, name, round(span, 8), round(ripple, 6))
    save(
        "dimensions.csv",
        "work_deg design g r OD_mm OA_mm AB_mm DB_mm BP_mm height_range_um speed_ripple_pct",
        rows,
    )
    save("extrema.csv", "work_deg design angle_from_mid_deg y_minus_mid_um", extrema)
    save("trajectory.csv", "design angle_deg x_mm y_mm minus_dx_dtheta_mm_per_rad", trajectory)


def calibrate(parts, actual, axes, noise=None):
    # Three measured heights. The assembly-specific length errors are never read by the control rule.
    sample = np.radians([-60.0, 0.0, 60.0])

    def signature(q):
        x, y = circles(sample, q)
        sig = y[..., [0, 2]] - y[..., [1]]
        if len(axes) == 3:
            sig = np.column_stack((np.atleast_2d(sig), np.atleast_1d(x[..., 0] - x[..., 2])))
        return sig.reshape(q.shape[:-1] + (-1,))

    reference = signature(parts)
    jac = np.stack(
        [(signature(parts + np.eye(5)[k] * 1e-4) - reference) / 1e-4 for k in axes], axis=-1
    )
    differences = reference - signature(actual)
    if noise is not None:
        differences -= np.column_stack((noise[:, [0, 2]] - noise[:, [1]], noise[:, 3]))
    command = np.clip(differences @ np.linalg.pinv(jac).T, -0.15, 0.15)
    change = np.zeros_like(actual)
    change[:, axes] = np.round(command, 3)  # nearest micrometre
    return change


def assembly():
    # Same mismatches in physical millimetres for each design. No rescaling after perturbation.
    test = np.random.default_rng(782106).uniform(-0.020, 0.020, size=(512, 5))
    angles = np.radians(np.linspace(-60, 60, 1201))
    summary = []
    raw = []
    for name, ratio in [("Norton", NORTON[120]), ("formula", design(120))]:
        parts = dimensions(*ratio)
        actual = parts + test
        for label, axes in [
            ("fixed", ()),
            ("OD", (0,)),
            ("BP", (4,)),
            ("both", (0, 4)),
            ("travel", (0, 1, 4)),
        ]:
            delta = calibrate(parts, actual, axes) if axes else np.zeros_like(actual)
            x, y = circles(angles, actual + delta)
            assert np.all(np.diff(x, axis=1) < 0)
            height = 1000 * np.ptp(y, axis=1)
            travel = x[:, 0] - x[:, -1]
            for i, (err, corr, h, s) in enumerate(zip(test, delta, height, travel)):
                raw.append(
                    [
                        name,
                        label,
                        i,
                        *np.round(1000 * err, 8),
                        corr[0] * 1e3,
                        corr[4] * 1e3,
                        corr[1] * 1e3,
                        h,
                        s,
                    ]
                )
            summary.append(
                [
                    name,
                    label,
                    *np.percentile(height, [50, 95, 100]),
                    np.max(abs(travel - 100)) * 1e3,
                    np.sum(np.max(abs(delta), axis=1) >= 0.15),
                ]
            )
            print(name, label, summary[-1][2:])
    save(
        "assembly.csv",
        "design adjust id OD_err_um OA_err_um AB_err_um DB_err_um BP_err_um OD_correction_um BP_correction_um OA_correction_um height_range_um travel_mm",
        raw,
    )
    save(
        "summary.csv",
        "design adjust median_um p95_um max_um max_abs_travel_error_um at_travel_limit",
        summary,
    )


def unseen():
    # Held-out independent parts, plus metrology error on 3 heights and 1 travel reading.
    rng = np.random.default_rng(193021)
    errors = rng.uniform(-0.020, 0.020, (1024, 5))
    noise = rng.uniform(-0.001, 0.001, (1024, 4))
    angles = np.radians(np.linspace(-60, 60, 1201))
    rows = []
    summary = []
    for name, ratio in [("Norton", NORTON[120]), ("formula", design(120))]:
        parts = dimensions(*ratio)
        actual = parts + errors
        for mode in ["fixed", "travel"]:
            delta = (
                calibrate(parts, actual, (0, 1, 4), noise)
                if mode == "travel"
                else np.zeros_like(actual)
            )
            x, y = circles(angles, actual + delta)
            assert np.all(np.diff(x, axis=1) < 0)
            h = np.ptp(y, axis=1) * 1e3
            s = (x[:, 0] - x[:, -1] - 100) * 1e3
            for j in range(len(h)):
                rows.append(
                    [
                        name,
                        mode,
                        j,
                        *np.round(1000 * errors[j], 8),
                        *np.round(1000 * noise[j], 8),
                        *np.round(1000 * delta[j, [0, 1, 4]], 1),
                        h[j],
                        s[j],
                    ]
                )
            summary.append(
                [
                    name,
                    mode,
                    *np.percentile(h, [50, 95, 100]),
                    *np.percentile(abs(s), [50, 95, 100]),
                    np.sum(np.max(abs(delta), axis=1) >= 0.15),
                ]
            )
    save(
        "unseen.csv",
        "design adjust id OD_err_um OA_err_um AB_err_um DB_err_um BP_err_um y1_err_um y2_err_um y3_err_um travel_err_um OD_correction_um OA_correction_um BP_correction_um height_range_um signed_travel_error_um",
        rows,
    )
    save(
        "unseen_summary.csv",
        "design adjust median_um p95_um max_um median_abs_travel_error_um p95_abs_travel_error_um max_abs_travel_error_um at_travel_limit",
        summary,
    )


if __name__ == "__main__":
    survey()
    assembly()
    unseen()
