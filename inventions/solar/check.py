"""Recompute the reported comparisons from saved data. Only Python standard library."""

import csv, json, math
from pathlib import Path
from cmath import exp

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


s = table("deep/fig8.csv")
for n, answer in [
    (10, [89.03959, 89.03959]),
    (20, [89.27375, 89.46838]),
    (32, [89.36633, 89.55453]),
]:
    chk(
        f"Film {n} layers, %",
        [
            100 * (1 - float(r["cost"]))
            for r in s
            if r["layers"] == str(n) and r["design"] in ("polished", "normal")
        ],
        answer,
        0.00001,
    )
t = table("deep/stress.csv")
for e, a, b in [("independent", 256, 227), ("common", 222, 228)]:
    for angle, key, count in [
        ("normal", "normal", a),
        ("random", "balanced", b),
        ("45deg", "balanced", 256),
    ]:
        sample = [r for r in t if r["error"] == e and r["test"] == angle]
        assert (
            len(sample) == 256
            and sum(float(r[key]) > float(r["polished"]) for r in sample) == count
        )

from cmath import exp

# Scalar Fresnel recursion from the substrate back to air, including the finite Si layer.
with (root / "deep/spectrum300.csv").open() as stream:
    data = [list(map(float, row)) for row in list(csv.reader(stream))[1:]]
assert len(data) == 300


def absorbed(thickness):
    index = [1] + [math.sqrt(2 + (i % 2)) for i in range(len(thickness))]
    total = 0
    light = 0
    for j, (wl, n, k, weight) in enumerate(data):
        if j in (0, len(data) - 1):
            weight *= 0.5
        substrate = complex(n, k)
        wave = (index[-1] - substrate) / (index[-1] + substrate)
        for i in range(len(thickness), 0, -1):
            a, b = index[i - 1 : i + 1]
            reflection = (a - b) / (a + b)
            wave *= exp(4j * math.pi * b * thickness[i - 1] / wl)
            wave = (reflection + wave) / (1 + reflection * wave)
        total += weight
        light += weight * (1 - abs(wave) ** 2) * (1 - math.exp(-4 * math.pi * k * 30000 / wl))
    return light / total


for row in s:
    layers = json.loads(row["thickness_nm"])
    assert len(layers) == int(row["layers"]) and all(30 <= x <= 250 for x in layers)
    assert abs(absorbed(layers) + float(row["cost"]) - 1) < 1e-9
angles = {
    r["design"]: 100 * float(r["absorption"])
    for file in ("balanced_angles", "combined_angles")
    for r in table("deep/" + file + ".csv")
    if (r["layers"], r["deg"]) == ("32", "45")
}
chk(
    "At 45 degrees, %",
    [angles[k] for k in ("polished", "normal", "balanced")],
    [74.76476, 69.21506, 78.68381],
    1e-5,
)

print("OK")
