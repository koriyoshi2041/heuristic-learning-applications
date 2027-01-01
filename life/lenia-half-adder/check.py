"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import csv
import json
from collections import Counter


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def records(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line]


t = rows("output/all_inputs.csv")
assert [
    sum(int(r["ok"]) for r in t if r["design"] == k and r["changed"] not in "UV")
    for k in ("adder", "twin")
] == [60, 64]
left = records("complete/redesign.jsonl")
right = records("complete/twin.jsonl")


def inputs(r):
    return tuple(int(i >= 0) for i in r["initial"][:2])


counts = []
for a, n in [(left, 900), (right, 676)]:
    assert len({tuple(r["initial"]) for r in a}) == len(a) == n
    counts.append(Counter(map(inputs, a)))
    for r in a:
        total = sum(inputs(r))
        target = total // 2 if a is left else total % 2
        assert all(
            int(r["powers"][t - 370] >= 42.70482479) == target for t in (390, 391)
        )
assert sum(v * counts[1][k] for k, v in counts[0].items()) == 396900
print("PASS  lenia-half-adder")
