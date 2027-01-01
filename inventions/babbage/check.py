"""Recompute the reported comparisons from saved data. Only Python standard library."""

import csv, json, statistics as st
from pathlib import Path

root = Path(__file__).resolve().parent


def table(path):
    with (root / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def obj(path):
    return json.loads((root / path).read_text(encoding="utf-8"))


def chk(label, data, expected, tol):
    print(label, *[f"{x:.6f}" for x in data])
    assert len(data) == len(expected) and all(abs(a - b) < tol for a, b in zip(data, expected)), (
        data,
        expected,
    )


b = obj("bound.json")
assert b["design_peak_bound"] / b["lower_bound_peak"] < 1.00102 and b["design_floor_bound"] > 0.135
chk(
    "Cam torque, Nm",
    [float(q["nominal_peak_Nm"]) for q in table("comparison.csv")],
    [4.50574855, 1.71974122, 2.2492990, 2.1650669],
    0.000001,
)
v = table("fresh.csv")
assert len(v) == 2048
for n, k in [(60, 143), (28, 0)]:
    h = [q for q in v if int(q["preload_N"]) == n]
    assert len(h) == 1024 and sum(float(q["min_Nm"]) < 0 for q in h) == k
    if n == 28:
        chk(
            "Shifted cam, median reduction in percent",
            [st.median(100 * float(q["reduction"]) for q in h)],
            [21.69],
            0.006,
        )
g = {q["case"]: float(q["floor_Nm"]) for q in table("bench/guard.csv")}
assert g["chord"] < 0.135 < g["cubic"]

profile = table("design.csv")
assert len(profile) == 18000
for row in profile:
    force = 60 + 4 * (float(row["R_mm"]) - 85)
    torque = 2 * force * float(row["dr_dphi"]) / 1000
    assert abs(torque - float(row["torque_Nm"])) < 1e-8
drive = table("cycle.csv")
for i, row in enumerate(drive):
    cam = profile[(i * 5) % len(profile)]
    assert abs(float(row["nominal_Nm"]) + float(cam["torque_Nm"]) - float(row["design_Nm"])) < 1e-6

print("OK")
