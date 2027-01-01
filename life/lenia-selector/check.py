"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json
from itertools import groupby, product


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def records(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line]


d = obj("independent.json")
assert len(d["states"]) == 64
for code, n in product(range(256), range(8)):
    a, b, c = n >> 2, (n >> 1) & 1, n & 1
    keys = []
    for i in range(4):
        keys.extend([(code >> (i + 4 * a)) & 1, b ^ (i >> 1), c ^ (i & 1)])
    mass = d["states"]["".join(map(str, keys))]["mass"]
    assert (mass > 42.70482479) == ((code >> n) & 1)
replay = records("full-adder.jsonl")
assert len(replay) == 8
for r in replay:
    hi, lo = r["detectors"]
    assert 2 * (hi > 42.70482479) + (lo > 42.70482479) == sum(r["bits"])
v = [r for r in records("validation.jsonl") if r["radius"] == 1]
assert len(v) == 512
assert [
    sum((r["early"][i] > 42.70482479) != r["expect"] for r in v) for i in (1, 4)
] == [0, 3]
print("PASS  lenia-selector")
