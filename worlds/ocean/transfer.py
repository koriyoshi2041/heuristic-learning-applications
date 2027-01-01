"""Two-number heuristic derived using a single artificial settling speed.
Check it against depth groups, with angular bounds for any regular five-panel ring.
"""

from filters import *


# Decisions use only mean settling speed and current speed. Degree tilt from downward vertical.
def decide(r):
    return ("fixed" if r <= 0.25 else "drift"), 72.0 - 8.0 * r


def oracle5(w, q):
    # Search for an upper bound on all regular five-mouth rings. A finite set of flows
    # gives an upper bound at each tilt. The tilt Lipschitz constant is <=1+mean(w).
    mean = tilted(w, q)
    step = 1.0
    grid = np.arange(0.0, 180.0 + step / 2, step)
    y = score(mean, 1.0, 5, grid, 11, 7, 90)
    cap = np.maximum(y, 0) + (1 + w @ q) * RAD * step / 2
    keep = grid[cap >= y.max() - 0.007]
    # Safe truncation by explicitly including the excluded bins' upper bound.
    dropped = cap[cap < y.max() - 0.007].max(initial=0)
    fine = np.unique(np.clip((keep[:, None] + np.linspace(-0.5, 0.5, 21)).ravel(), 0, 180))
    vals = score(mean, 1.0, 5, fine, 31, 19, 90)
    high = max(dropped, vals.max() + (1 + w @ q) * RAD * 0.025)
    tilt = fine[vals.argmax()]
    lo = score(mean, 1.0, 5, [tilt], 451, 181, 90)[0] - RAD * 0.2
    return max(0, lo), high, tilt


def run(name, x, q, r):
    mode, tilt = decide(r)
    U = x @ q / r
    w = x / U
    # Normalized by water speed. All tested rings are allowed to orient freely at construction.
    lo, hi, best = oracle5(w, q)
    chosen = r
    plain = r
    if mode == "fixed":
        raw = score(tilted(w, q), 1.0, 5, [tilt], 901, 361, 90)[0]
        chosen = max(0, raw - RAD * 0.1)
        plain = max(0, score(tilted(w, q), 1.0, 5, [71.0], 901, 361, 90)[0] - RAD * 0.1)
    assert chosen <= max(r, hi) + 1e-10
    winner = "fixed" if lo > r else "drift" if hi < r else "unresolved"
    return dict(
        group=name,
        flow_mm_s=U,
        ratio=r,
        action=mode,
        tilt=tilt if mode == "fixed" else "",
        candidate_tilt=best,
        guarantee=chosen,
        crown_lo=lo,
        crown_hi=hi,
        certified=winner,
        relative_regret_upper=1 - chosen / max(r, hi),
        constant19_regret_upper=1 - plain / max(r, hi),
    )


if __name__ == "__main__":
    # Show the data used to choose the intercept, slope and threshold.
    for r in [0, 0.05, 0.1, 0.15, 0.2, 0.24, 0.245, 0.25]:
        w = np.array([r])
        q = np.ones(1)
        a = search(w, q, 1.0, 5)
        print("single", r, a, score(tilted(w, q), 1.0, 5, [a], 121, 31, 90)[0])
    w = fall(diam, speed)
    heavy = fall(np.array([pellet_diameter]), np.array([pellet_speed]))
    ratios = [
        0.01,
        0.05,
        0.1,
        0.15,
        0.2,
        0.23,
        0.24,
        0.245,
        0.25,
        0.251,
        0.255,
        0.26,
        0.27,
        0.30,
        0.5,
        1.0,
        2.0,
    ]
    rows = []
    for name, x in [(str(int(z)) + "m", w[depth == z]) for z in np.unique(depth)] + [
        ("ballast", heavy)
    ]:
        rows.extend(run(name, x, np.full(len(x), 1 / len(x)), r) for r in ratios)
    z = w[depth == 250]
    x = np.r_[z, heavy]
    q = np.r_[np.full(len(z), 0.95 / len(z)), 0.05]
    rows.extend(run("250m+5%ballast", x, q, r) for r in ratios)
    write("transfer.csv", rows)
    for name in dict.fromkeys(row["group"] for row in rows):
        group = [row for row in rows if row["group"] == name]
        print(
            name,
            "bound",
            max(r["relative_regret_upper"] for r in group),
            "mean",
            np.mean([r["relative_regret_upper"] for r in group]),
        )
        print(
            "unclear/mismatch",
            [(r["ratio"], r["certified"]) for r in group if r["certified"] != r["action"]],
        )
        print("example", next(r for r in group if r["ratio"] == 0.251))
    groups = [row for row in rows if row["group"] in {"50m", "100m", "250m", "400m"}]
    for key in ["relative_regret_upper", "constant19_regret_upper"]:
        print(
            key,
            "max",
            max(row[key] for row in groups),
            "mean",
            np.mean([row[key] for row in groups]),
        )
    contrast = {row["group"]: row["certified"] for row in rows if row["ratio"] == 0.251}
    assert contrast["250m"] == "drift" and contrast["250m+5%ballast"] == "fixed"
    check = next(row for row in groups if row["group"] == "100m" and row["ratio"] == 0.25)
    # Undo the angular correction. Even this sampled minimum is an upper bound on the true minimum.
    sampled = (1 - check["constant19_regret_upper"]) * max(
        check["ratio"], check["crown_hi"]
    ) + 0.1 * RAD
    print("100m at r=0.25, minimum loss from constant 19 degrees vs drift:", 1 - sampled / 0.25)
    assert (
        1 - sampled / 0.25 > 0.0647 and max(row["relative_regret_upper"] for row in groups) < 0.0296
    )
