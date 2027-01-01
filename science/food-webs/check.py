"""Recompute the reported comparisons from the included evaluation tables."""

import csv
import math
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE / "tables" / (name + ".csv")).open(
        encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


def avg(data, field):
    return mean(float(r[field]) for r in data)


def verify(label, value, reference, tol=0.000051):
    assert math.isfinite(value) and abs(value - reference) <= tol, (
        label,
        value,
        reference,
    )
    print(f"{label}  {value:.6f}")


d = rows("mangal_29")
assert len(d) == 29
for k, v in [
    ("broad", 6.50486),
    ("L3norm", 6.074485),
    ("HRG6000", 5.300),
    ("EdgePredict_TopK_fixed_downstream", 4.488128),
]:
    verify(k, avg(d, k), v, 0.00051)
assert all(float(r["broad"]) > float(r["EdgePredict_TopK_fixed_downstream"]) for r in d)


# Match each of the 50 masks per study, then average across the 29 studies.
masks = rows("masks")
assert len(masks) == 1450 and len({r["name"] for r in d}) == 29
checks = [
    ("broad", 6.504860, 0), ("HRG6000", 5.299927, 28),
    ("SPM", 5.836826, 26), ("L3", 5.456546, 25),
    ("L3norm", 6.074485, 21), ("LO0.1", 6.320002, 18),
]
for r in d:
    group = [m for m in masks if m["name"] == r["name"]]
    assert len(group) == 50 and {int(m["seed"]) for m in group} == set(range(660000, 660050))
    for key, _, _ in checks:
        assert all(0 <= float(m[key]) <= 10 for m in group)
        assert abs(avg(group, key) - float(r[key])) < 1e-10
for key, ref, wins in checks:
    verify("matched masks " + key, avg(d, key), ref, 1e-6)
    assert sum(float(r["broad"]) > float(r[key]) for r in d) == wins
