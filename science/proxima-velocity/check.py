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


for table, model, v in [
    ("integrate_all", "split", 1.104000),
    ("compare_all", "rule_ou80", 1.113402),
    ("compare_all", "rule_prior", 1.103851),
    ("live_future_all", "qp_qp", 1.262997),
]:
    d = [
        float(r["res"])
        for r in rows(table)
        if r["set"] == "NIRPS" and r["model"] == model
    ]
    assert len(d) == 144
    verify(model, math.sqrt(mean(x * x for x in d)), v)
