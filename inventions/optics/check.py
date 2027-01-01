"""Recompute the reported comparisons from saved data. Only Python standard library."""

import csv, json, math, statistics as st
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


p = table("fields.csv")
chk(
    "Lens, um",
    [
        math.sqrt(
            st.mean(
                float(r["rms_to_joint_centroid_um"]) ** 2
                for r in p
                if r["case"] == "fresh" and r["design"] == k
            )
        )
        for k in ("catalog", "rounded")
    ],
    [6.243184, 4.804265],
    0.00001,
)


def radius(name, angle=None):
    rows = [
        r
        for r in p
        if r["case"] == "fresh"
        and r["design"] == name
        and (angle is None or abs(float(r["angle_deg"]) - angle) < 1e-6)
    ]
    assert len(rows) == (130 if angle is None else 13)
    return math.sqrt(st.mean(float(r["rms_to_joint_centroid_um"]) ** 2 for r in rows))


chk(
    "At 1.3 degrees, micrometres",
    [radius(k, 1.3) for k in ("catalog", "rounded")],
    [5.31, 2.67],
    0.006,
)
assert 0.230 < 1 - radius("rounded") / radius("catalog") < 0.231
assert radius("catalog", 0.1) < radius("rounded", 0.1)
lenses = obj("lenses.json")
for name in ("catalog", "rounded"):
    assert (
        abs(sum(lenses[name]["t"]) - 6.5) < 1e-8
        and lenses[name]["plane"] == lenses["catalog"]["plane"]
    )

print("OK")
