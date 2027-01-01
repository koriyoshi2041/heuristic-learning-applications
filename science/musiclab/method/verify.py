"""Independently recalculate held-out forecasts in the standard library."""

from pathlib import Path
from collections import Counter
import csv, statistics

ROOT = Path(__file__).resolve().parent


def table(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


orders = {
    (int(t["experiment"]), int(t["world"])): list(
        map(int, t["song_indices_in_order"].split())
    )
    for t in table("orders.csv")
}
songs = list(range(1, 49))
scores = {k: [] for k in ["rank", "power_count", "linear", "early", "archive"]}
for t in table("test_worlds.csv"):
    if int(t["prefix"]) != 100:
        continue
    e, w = int(t["experiment"]), int(t["world"])
    assert 5 <= w <= 8
    early = Counter(orders[e, w][:100])
    base = Counter(orders[e, 9])
    arch = Counter(i for k in range(1, 5) for i in orders[e, k])
    actual = Counter(orders[e, w][100:600])
    assert sum(actual.values()) == 500

    def weights(s):
        x = early[s]
        r = (
            1
            + sum(early[k] > x for k in songs)
            + 0.5 * (sum(early[k] == x for k in songs) - 1)
        )
        q = base[s] / sum(base.values())
        h = arch[s] / sum(arch.values())
        if e == 1:
            return dict(
                rank=(q * h * h / r) ** 0.25,
                power_count=((x + 1) * q * q * h * h) ** 0.25,
                linear=0.25 * x / 100 + 0.20 * q + 0.55 * h,
                early=x,
                archive=h,
            )
        return dict(
            rank=(q**3 * h / (r * r)) ** 0.25,
            power_count=((x + 1) ** 3 * q**3 * h) ** 0.25,
            linear=0.45 * x / 100 + 0.05 * q + 0.50 * h,
            early=x,
            archive=h,
        )

    z = {s: weights(s) for s in songs}
    for rule in scores:
        scale = sum(z[s][rule] for s in songs)
        tv = sum(abs(z[s][rule] / scale - actual[s] / 500) for s in songs) * 50
        assert abs(tv - float(t[rule])) < 1e-6
        scores[rule].append(tv)
assert len(scores["rank"]) == 8
for k, v in scores.items():
    print(k, round(statistics.mean(v), 5))
print(
    "wins vs tuned counts",
    sum(x < y for x, y in zip(scores["rank"], scores["power_count"])),
)
