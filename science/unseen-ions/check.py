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


for k, v, w in [("vote", 0.920813, 0.959533), ("tau", 0.914819, 0.955515)]:
    d = [r for r in rows("ions-repeats") if r["name"] == k]
    assert len(d) == 6
    verify(k, mean((float(r["tpr"]) + float(r["tnr"])) / 2 for r in d), v)
    verify(k + " AUROC", avg(d, "auc"), w)
