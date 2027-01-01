"""Recompute the reported comparisons from saved data. Only Python standard library."""

import csv, json, math
from pathlib import Path
from cmath import exp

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


chk(
    "Jansen drift, mm",
    [float(s["drift"]) for s in table("comparison.csv")],
    [2.86264943, 1.9055576, 0.39513527, 0.31910460],
    1e-6,
)
z = table("tolerances.csv")
paired = {(int(r["trial"]), r["stages"]): float(r["drift_fixed"]) for r in z}
assert len(paired) == 2048 and all(paired[(i, "2")] < paired[(i, "0")] for i in range(512))
for r in table("hardware/backlash.csv"):
    if r["clearance_mm"] == "0.05" and r["wall1"] == r["wall2"] == "1":
        chk(
            "Slot, mm",
            [float(r["drift_mm"]), float(r["envelope_mm"])],
            [0.40576849, 0.47927668],
            1e-6,
        )

from cmath import exp


def join(p, r, q, s, side):
    axis = q - p
    d = abs(axis)
    along = (d * d + r * r - s * s) / (2 * d)
    return p + axis / d * (along + side * 1j * math.sqrt(r * r - along * along))


def foot(t, q):
    crank = exp(1j * math.radians(t + q[0]))
    for i in range(1, len(q), 2):
        crank += complex(q[i], q[i + 1])
        crank /= abs(crank)
    pin = 15 * crank
    base = complex(-38, -7.8)
    x = join(pin, 50, base, 41.5, -1)
    w = join(pin, 61.9, base, 39.3, 1)
    v = join(base, 40.1, x, 55.8, 1)
    u = join(v, 39.4, w, 36.7, -1)
    return join(w, 49, u, 65.7, 1)


for stage, q in {"0": [0], **obj("motor.json")}.items():
    x = [foot(290 + i / 200, q).real for i in range(30001)]
    step = x[-1] - x[0]
    err = [h - x[0] - i * step / 30000 for i, h in enumerate(x)]
    assert abs(step - 56.12829873) < 1e-7
    assert abs(max(err) - min(err) - float(table("comparison.csv")[int(stage)]["drift"])) < 1e-7

print("OK")
