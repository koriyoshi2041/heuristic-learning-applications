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


d = rows("test_songs")
groups = {(r["experiment"], r["world"]) for r in d}
assert len(groups) == 8 and len(d) == 384
for field, ref in [("power_count", 16.54), ("rank", 15.42)]:
    scores = []
    for key in sorted(groups):
        g = [r for r in d if (r["experiment"], r["world"]) == key]
        assert sum(int(r["future_count"]) for r in g) == 500
        scores.append(sum(abs(float(r[field]) - float(r["future_pct"])) for r in g) / 2)
    verify(field + " TV (%)", mean(scores), ref, 0.005)

for exp, wins in [("1", 65), ("2", 66)]:
    d = [r for r in rows("resplit") if r["experiment"] == exp]
    assert (
        len(d) == 70
        and sum(float(r["rank"]) < float(r["power_count"]) for r in d) == wins
    )
for name, v in [("old_only", 17.84), ("new_control", 14.72)]:
    verify(
        name, avg([r for r in rows("shift") if r["source"] == name], "rank"), v, 0.005
    )
