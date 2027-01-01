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
