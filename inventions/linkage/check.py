"""Recompute the reported comparisons from saved data. Only Python standard library."""

import csv, statistics as st
from pathlib import Path

root = Path(__file__).resolve().parent


def table(path):
    with (root / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def chk(label, data, expected, tol):
    print(label, *[f"{x:.6f}" for x in data])
    assert len(data) == len(expected) and all(abs(a - b) < tol for a, b in zip(data, expected)), (
        data,
        expected,
    )


v = table("trajectory.csv")


def stroke(s):
    y = [float(r["y_mm"]) for r in v if r["design"] == s]
    return (max(y) - min(y)) * 1000


chk("Hoeken sampled, um", list(map(stroke, ("Norton", "formula"))), [9.995693, 9.250347], 0.001)

from certificate import main

main()
u = table("unseen.csv")
medians = []
for design, adjust in [("formula", "fixed"), ("formula", "travel"), ("Norton", "travel")]:
    values = [
        float(row["height_range_um"])
        for row in u
        if row["design"] == design and row["adjust"] == adjust
    ]
    assert len(values) == 1024
    medians.append(st.median(values))
chk("Tolerance test, median micrometres", medians, [20.645702, 10.538745, 11.100679], 1e-6)

print("OK")
