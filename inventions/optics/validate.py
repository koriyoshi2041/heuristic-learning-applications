from fixed import *
from repair import repair
import json

with open(root / "fixed.csv") as f:
    pool = {(x["front"], x["back"]): x for x in csv.DictReader(f)}
by_rms = sorted(pool, key=lambda p: float(pool[p]["train_um"]))
best = by_rms[0]
practical = next(p for p in by_rms if float(pool[p]["edge1"]) >= 0.85)


def load(g):
    p = pool[g]
    return g, 1 / np.array([p["r1"], p["r2"], p["r3"]], float), (float(p["t1"]), float(p["t2"]))


lenses = {
    "catalog": (AC, 1 / radii, T),
    "refit": load(AC),
    "thin": load(APO),
    "free_winner_reworked": load(("N-FK58", "N-LASF31A")),
    "nominal": load(best),
    "margin": load(practical),
    "rounded": repair(),
    "economy": repair(("N-BAK2", "SF5")),
}
va = tuple(np.linspace(0.15, 1.95, 13))
vw = tuple(np.linspace(440, 695, 18))
cases = {
    "train": (SPECTRUM, FIELDS),
    "holdout": (vw, va),
    "F_d_C": (FDC, FIELDS),
    "fresh": (tuple(np.arange(445, 700, 20)), tuple(np.arange(0.1, 2.0, 0.2))),
    "outer": (vw, (2.25, 2.5, 2.75, 3.0)),
}


def verify():
    data = {}
    with (
        open(root / "fields.csv", "w", newline="") as f,
        open(root / "results.csv", "w", newline="") as tab,
    ):
        out = csv.writer(f)
        out.writerow(["design", "case", "angle_deg", "wl_nm", "rms_to_joint_centroid_um"])
        totals = csv.writer(tab)
        totals.writerow(
            ["design", "case", "rms_um", "refocused_rms_um", "refocused_plane_mm", "worst_angle_um"]
        )
        for name, (g, c, t) in lenses.items():
            assert abs(parax(c, g, t)[0] - EFL) < 0.001 and abs(sum(t) - 6.5) < 1e-8
            assert np.min(edge(c, t)) >= 0.75
            result = dict(
                glass=g,
                radii=(1 / c).tolist(),
                t=t,
                edges=edge(c, t).tolist(),
                plane=PLANE,
                glass_data=[G[x][2:].tolist() for x in g],
            )
            data[name] = result
            print(name, g)
            for k, (w, a) in cases.items():
                _, s, u = stats(c, g, t, w, a, focus=PLANE, nr=10, na=30)
                p, v, _ = stats(c, g, t, w, a, nr=10, na=30)
                assert abs(stats(c, g, t, w, a, focus=PLANE, nr=5, na=12)[1] - s) < 1e-4
                by_angle = np.sqrt((u * u).mean(1))
                result[k] = s
                totals.writerow([name, k, s, v, p, np.max(by_angle)])
                print(k, round(s, 4), round(v, 4), by_angle.round(2))
                for ang, row in zip(a, u):
                    for wave, y in zip(w, row):
                        out.writerow([name, k, ang, wave, y])
    (root / "lenses.json").write_text(json.dumps(data, indent=2) + "\n")


def tolerances():
    rng = np.random.default_rng(20270101)
    with open(root / "tolerance.csv", "w", newline="") as f:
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
                "calibrated_um",
                "calibrated_bfd_mm",
            ]
        )
        series = {k: [] for k in lenses}
        for i in range(256):
            dr = rng.uniform(-0.0005, 0.0005, 3)
            dt = rng.uniform(-0.02, 0.02, 2)
            for name, (g, c, t) in lenses.items():
                u = c / (1 + dr)
                d = tuple(t + dt)
                plane = PLANE - sum(dt)
                ref = stats(u, g, d, nr=5, na=8)[0]
                a, b = [
                    stats(u, g, d, vw[::2], va[::2], focus=p, nr=4, na=8)[1] for p in (plane, ref)
                ]
                edges = edge(u, d)
                series[name].append([a, b, edges[0]])
                out.writerow([i, name, *dr, *dt, *edges, a, b, ref])
        for k, v in series.items():
            x = np.array(v)
            print(
                k,
                "median & p95",
                np.quantile(x[:, :2], [0.5, 0.95], axis=0).round(4),
                "wins v catalog",
                np.sum(x[:, :2] < np.array(series["catalog"])[:, :2], axis=0),
                "below .75",
                sum(x[:, 2] < 0.75),
            )


if __name__ == "__main__":
    verify()
    tolerances()
