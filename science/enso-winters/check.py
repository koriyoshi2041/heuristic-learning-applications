"""Recalculate the headline quantities from the released tables."""

import csv, math
from statistics import mean
from pathlib import Path

here = Path(__file__).resolve().parent


def rows(k):
    with (here / "tables" / (str(k) + ".csv")).open(
        encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


def correlation(a, b):
    x = [v - mean(a) for v in a]
    y = [v - mean(b) for v in b]
    return sum(u * v for u, v in zip(x, y)) / math.sqrt(
        sum(i * i for i in x) * sum(i * i for i in y)
    )


def metrics(d, k, y):
    p = [float(r[k]) for r in d]
    t = [float(r[y]) for r in d]
    return (
        correlation(p, t),
        sum(a * b > 0 for a, b in zip(p, t)),
        math.sqrt(mean((a - b) ** 2 for a, b in zip(p, t))),
    )


def verify(d, k, y, c, s, e):
    x, n, r = metrics(d, k, y)
    assert abs(x - c) < 0.00001 and n == s and abs(r - e) < 0.00001, (k, x, n, r)
    print(k, f"r={x:.5f}", n, f"RMSE={r:.5f}")


d = rows("new_winters")
assert [int(r["year"]) for r in d] == list(range(2018, 2026))
f = rows("indian_features")
for r in d:
    adjust = math.fsum(float(x["weight"]) * float(x[r["year"]]) for x in f)
    assert math.isclose(adjust + float(r["bare"]), float(r["ind"]), abs_tol=1e-8)
verify(d, "ind", "y", 0.782019, 6, 0.649641)
verify(d, "bare", "y", 0.561874, 3, 0.995021)
verify(d, "rule", "y", 0.431678, 4, 1.082065)
assert (
    abs(metrics([r for r in d if r["year"] != "2023"], "ind", "y")[0] - 0.442) < 0.00051
)
z = rows("adjacent_realized")
assert len(z) == 24
for a, b in zip(rows("adjacent_sealed"), z, strict=True):
    assert a["issue"] == b["issue"] and a["lead"] == b["lead"]
    assert all(
        abs(float(a[k]) - float(b[k])) < 1e-10
        for k in ("bare", "ind", "both", "original", "winter_formula")
    )
for lead, c, q in [
    (19, 0.648379, 0.504042),
    (20, 0.487697, 0.455512),
    (21, 0.36891, 0.411515),
]:
    g = [r for r in z if int(r["lead"]) == lead]
    assert len(g) == 8
    print("Lead", lead)
    for k, ref in [("ind", c), ("bare", q)]:
        v = next(
            r
            for r in rows("adjacent_metrics")
            if r["method"] == k and int(r["lead"]) == lead
        )
        verify(g, k, "truth", ref, int(v["sign"]), float(v["rmse"]))
