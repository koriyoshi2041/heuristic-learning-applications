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


d = rows("test_plus")
assert len(d) == 29
for name, v in [
    ("r1_0.4", 0.821225),
    ("genie0.5", 0.780),
    ("r1_0", 0.586),
    ("density_peaks", 0.488),
]:
    verify(name, avg(d, name), v, 0.00051)
