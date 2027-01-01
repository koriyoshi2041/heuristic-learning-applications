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


def weighted(d, k):
    return sum(int(r["n"]) * float(r[k]) for r in d) / sum(int(r["n"]) for r in d)


d = [r for r in rows("maze") if r["split"] == "test"]
assert len(d) == 9 and sum(int(r["n"]) for r in d) == 2168
for k, v in [("route", 0.8755), ("Centaur70B", 0.9396), ("no_habit", 1.1060)]:
    verify(k, weighted(d, k), v)
