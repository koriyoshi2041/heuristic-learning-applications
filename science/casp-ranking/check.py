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


for k, v in [("count", 0.422959), ("independent", 0.351664), ("team443", 0.278966)]:
    d = [r for r in rows("both_detail") if r["method"] == k and r["target"] != "T1226"]
    assert len(d) == 21
    verify(k, avg(d, "penalty"), v)
