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


d = [r for r in rows("carpet_both") if int(r["id"]) > 4]
assert len(d) == 8088
for k, v in [
    ("former", 0.52315),
    ("new", 0.48374),
    ("hybrid", 0.47448),
    ("Centaur", 0.50821),
]:
    verify(k, avg(d, k), v)
r = next(
    r
    for r in rows("third_summary")
    if (r["kind"], r["stage"], r["method"]) == ("both", "all", "old")
)
assert int(r["trials"]) == 28025
verify("transfer old", float(r["base"]), 0.50186)
verify("transfer new", float(r["main"]), 0.47337)
