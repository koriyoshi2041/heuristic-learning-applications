"""Explicitly protect edge thickness during re-bending, then search rounded drawings."""

from fixed import *
from itertools import product


def repair(g=("N-FK51A", "N-KZFS11")):
    B = bundle(g, SPECTRUM, FIELDS, 4, 8)

    def cost(u):
        c, t = unpack(u, g)
        return np.r_[score(c, t, B, PLANE), 1e4 * np.minimum(edge(c, t) - 0.8501, 0)]

    y = least_squares(cost, np.r_[1.66, -2.35, 4.05], bounds=([-4.5, -4.5, 3.5], [4.5, 4.5, 4.9]))
    c, t = unpack(y.x, g)
    t = tuple(np.round(t, 2))
    center = np.round(1 / c, 2)
    choices = []
    for delta in product(range(-4, 5), repeat=3):
        r = np.round(center + 0.01 * np.array(delta), 2)
        c = 1 / r
        if min(edge(c, t)) < 0.85 or abs(parax(c, g, t)[0] - EFL) > 0.001:
            continue
        s = np.linalg.norm(score(c, t, B, PLANE))
        choices.append((s, list(r)))
    return g, 1 / np.array(min(choices)[1]), t


def compare():
    from validate import lenses

    with open(root / "corners.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(
            [
                "design",
                "frac_r1",
                "frac_r2",
                "frac_r3",
                "dt1_mm",
                "dt2_mm",
                "edge1",
                "edge2",
                "train_um",
            ]
        )
        for name, (g, c, t) in lenses.items():
            vals = []
            edges = []
            for k in product((-1, 1), repeat=5):
                k = np.array(k)
                dt = 0.02 * k[3:]
                dr = 0.0005 * k[:3]
                d = t + dt
                u = c / (1 + dr)
                val = stats(u, g, d, focus=PLANE - sum(dt), nr=5, na=10)[1]
                vals.append(val)
                edges.append(edge(u, d)[0])
                out.writerow([name, *dr, *dt, *edge(u, d), val])
            print(name, "worst corner", max(vals), "min edge", min(edges))
    # New test points after the first tolerance run. All design choices frozen.
    rng = np.random.default_rng(732297)
    with open(root / "recheck.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(
            [
                "draw",
                "design",
                "frac_r1",
                "frac_r2",
                "frac_r3",
                "dt1_mm",
                "dt2_mm",
                "edge1",
                "edge2",
                "fixed_um",
            ]
        )
        klist = ["catalog", "nominal", "margin", "rounded", "economy"]
        values = {k: [] for k in klist}
        for i in range(512):
            dr = rng.uniform(-0.0005, 0.0005, 3)
            dt = rng.uniform(-0.02, 0.02, 2)
            for name in klist:
                g, c, t = lenses[name]
                d = t + dt
                u = c / (1 + dr)
                a = tuple(np.arange(0.1, 2.0, 0.2))
                w = tuple(np.arange(445, 700, 20))
                s = stats(u, g, d, w, a, focus=PLANE - sum(dt), nr=4, na=8)[1]
                out.writerow([i, name, *dr, *dt, *edge(u, d), s])
                values[name].append(s)
        for k, x in values.items():
            print(
                k,
                "median p95",
                np.quantile(x, [0.5, 0.95]),
                "wins over catalog & margin",
                np.sum(np.array(x) < values["catalog"]),
                np.sum(np.array(x) < values["margin"]),
            )


if __name__ == "__main__":
    g, c, t = repair()
    print(g, 1 / c, t, edge(c, t), parax(c, g, t), stats(c, g, t, focus=PLANE)[1])
    compare()
