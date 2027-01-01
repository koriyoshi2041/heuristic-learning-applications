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


d = rows("forecasts")


def difference(x, y):
    return abs(math.degrees(math.remainder(x - y, 2 * math.pi)))


for run, n, base, full in [("0", 274, 30.88, 2.52), ("1", 215, 69.36, 3.83)]:
    for m, ref in [("separate", base), ("full", full)]:
        g = [r for r in d if r["model"] == m and r["run"] == run]
        assert len(g) == n
        verify(
            run + " " + m,
            mean(
                difference(float(r["end_" + k]), float(r["pred_" + k]))
                for k in "ab"
                for r in g
            ),
            ref,
            0.005,
        )
