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


d = rows("pair-cv")
folds = {r["group"]: r["fold"] for r in d}
assert len(d) == 918 and len(folds) == 383 and len(set(folds.values())) == 5
assert all(folds[r["group"]] == r["fold"] for r in d)
for i, (r, score) in enumerate(zip(d, rows("geometry"), strict=True)):
    assert int(score["row"]) == i
    r["geometry_charge"] = score["geometry_charge"]
for k, v in [
    ("Extra_mean", 0.8970852535),
    ("geometry_charge", 0.9211751152),
    ("Extra_split", 0.9548156682),
]:
    a, b = ([float(r[k]) for r in d if float(r["y"]) == i] for i in (1, -1))
    verify(
        k, sum((x > y) + 0.5 * (x == y) for x in a for y in b) / (len(a) * len(b)), v, 1e-9
    )
