"""External dimensions, reconstructed rounding, angle transfer and local numerical controls."""

from linkage import NORTON, design, peak, save, ideal
from math import radians, sqrt
from scipy.optimize import minimize, minimize_scalar
import numpy as np


def measure(beta, g, r, crank=None):
    a = radians(beta / 2)
    x, y, v = ideal(np.linspace(-a, a, 24001), g, r)
    if crank is None:
        crank = 100 / (x[0] - x[-1])
    travel = crank * (x[0] - x[-1])
    return [
        g,
        r,
        crank,
        2 * r * crank,
        travel,
        peak(beta, g, r)[0] * travel / 100,
        100 * np.ptp(v) * 2 * a / (x[0] - x[-1]),
    ]


def main():
    controls = []

    def record(label, g, r, crank=None):
        controls.append([label, *measure(120, g, r, crank)])

    record("classic", 2, 2.5)
    record("printed_ratio", 2.625, 3.438)
    record("printed_final_mm", 81.07 / 30.88, 106.18 / 30.88, 30.88)
    record("inferred_halfstep", 2.625, 3.4375)
    record("velocity_table", 1.825, 2.238)
    g = 2.625
    best = minimize_scalar(
        lambda r: peak(120, g, r)[0],
        method="bounded",
        bounds=(3.4375, 3.4385),
        options={"xatol": 1e-13},
    )
    record("retune_r_only", g, best.x)
    record("formula", *design(120))
    # If unlimited physical dimensions are allowed, align the two endpoints of the half-interval.
    g = 200
    m = 2 * (1 - (g + 0.5) ** 2 / (g * g + g + 1))
    record("oversized", g, sqrt(g * g + g + 1 + 2 * g / m) / 2)
    save(
        "controls.csv",
        "source g r crank_mm AP_mm travel_mm height_range_um speed_ripple_pct",
        controls,
    )
    # Nominal designs from a single control table, including between-row interpolation as a separate control.
    rows = []
    for beta in [30, 60, 90, 120, 150, 180]:
        if beta in NORTON:
            start = NORTON[beta]
        else:
            start = np.mean([NORTON[beta - 10], NORTON[beta + 10]], axis=0)
        objective = lambda z: peak(beta, *z)[0]
        res = minimize(
            objective,
            start,
            method="Nelder-Mead",
            options={"maxiter": 800, "xatol": 2e-11, "fatol": 1e-9},
        )
        assert res.success
        for name, ratio in [
            ("table" if beta in NORTON else "interpolated", start),
            ("simplex", res.x),
            ("formula", design(beta)),
        ]:
            rows.append([beta, name, *measure(beta, *ratio)])
    save(
        "angles.csv",
        "angle_deg source g r crank_mm AP_mm travel_mm height_range_um speed_ripple_pct",
        rows,
    )


if __name__ == "__main__":
    main()
