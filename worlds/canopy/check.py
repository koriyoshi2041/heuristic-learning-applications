"""Independent projected-interval integration for the direct-light experiment."""

import csv
from math import sin, cos, radians, degrees, asin, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
with (ROOT / "pathway.csv").open() as file:
    cases = {(r["background"], r["target"]): r for r in csv.DictReader(file)}
alpha = 15
c = 4 / 3 * sin(radians(alpha))
shadow = 0.5 - c
inside = shadow / cos(radians(alpha))
s = (sqrt(5) - 1) / 4


def projected(angle):
    return sin(radians(angle + alpha))


def g(r):
    return 4 * r / (1 + 4 * r)


def bound(left):
    return (1 - left - shadow) * g(1) + (left - inside) * (g(s) - s * g(1))


assert abs(projected(-33) + s) < 1e-12 and abs(4 / (1 + 4 * s) ** 2 - g(1)) < 1e-12
shallow = degrees(asin(c)) - alpha
v = -alpha - degrees(asin((sqrt((1 + 4 * (1 - 2 * c)) * 5) - 1) / 4))


def folded(left):
    return [(-33, left - inside), (-90, inside), (75, 1 - left)]


shapes = {
    "shallow": [(shallow, 0.5)] * 2,
    "raised": [(shallow, 0.5), (75, 0.5)],
    "v": [(v, 0.5), (75, 0.5)],
    "facing": [(75, 0.5)] * 2,
    "shadow_rule": folded(0.5),
}


def gain(background, target):
    covered = []
    gains = []
    for i in range(-6, 4):
        pieces = target if i == 0 else background
        left = i * c - sum(projected(a) * length for a, length in pieces[:-1])
        value = 0
        for angle, length in pieces:
            right = left + projected(angle) * length
            lo, hi = sorted([left, right])
            visible = [(lo, hi)]
            for a, b in covered:
                visible = [
                    (x, y) for j, k in visible for x, y in [(j, min(a, k)), (max(j, b), k)] if x < y
                ]
            ratio = abs(projected(angle))
            if ratio > 1e-10:
                value += sum(y - x for x, y in visible) * g(ratio) / ratio
            covered.append((lo, hi))
            left = right
        gains.append(value)
    return gains[6:9]


assert len(cases) == 25
for (base, target), row in cases.items():
    exact = gain(shapes[base], shapes[target])
    for result, name in zip(exact, ("target_gain", "next_gain", "next2_gain")):
        assert abs(result - float(row[name])) < 2e-5
control = gain(shapes["shallow"], shapes["shallow"])[0]
first, next_plant, _ = gain(shapes["shallow"], shapes["raised"])
uniform = gain(shapes["raised"], shapes["raised"])[0]
ratios = [first / control - 1, 1 - next_plant / control, uniform / control]
assert [round(100 * x) for x in ratios] == [19, 95, 48]
print("Individual gain, neighbor loss, uniform retention (%)", *[round(x * 100, 2) for x in ratios])
for left, expected in [(0.5, 0.37985458), (0.45, 0.40457594)]:
    actual = gain(folded(0.5), folded(left))[0]
    assert abs(actual - bound(left)) < 1e-12 and abs(actual - expected) < 1e-8
    print("Length left of support, attained bound", left, round(actual, 8))
with (ROOT / "more_folds.csv").open() as stream:
    best = max(float(r["after_copy"]) for r in csv.DictReader(stream) if r["panels"] == "16")
assert abs(best - 0.3741068712) < 1e-9 and best < bound(0.5)
print("OK")
