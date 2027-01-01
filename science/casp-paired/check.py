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


wins = 0
total = 0
for year, n, v, w in [(15, 648, 0.845113, 0.862206), (16, 486, 0.847580, 0.863140)]:
    pairs = {}
    for r in rows(f"steps{year}"):
        key = (r["group"], r["chain"])
        pairs.setdefault(key, {}).setdefault(r["model"], []).append(float(r["lddt"]))
    assert len(pairs) == n
    for m, x in [("base", v), ("corrected", w)]:
        verify(f"{year} {m}", mean(mean(z[m]) for z in pairs.values()), x)
    wins += sum(mean(z["corrected"]) > mean(z["base"]) for z in pairs.values())
    total += len(pairs)
print("Improved pairs", wins, total)
assert wins == 1022 and total == 1134
