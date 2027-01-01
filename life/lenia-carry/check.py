"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json
from itertools import groupby, product
from collections import Counter


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def records(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line]


raw = records("actual4.jsonl")
assert len(raw) == 596
for bit, x, y, mass, out, ok, _ in raw:
    assert ok and int(mass > 42.70482479) == out == ((x + y) >> bit) & 1
z = Counter()
for r in obj("surgery.json"):
    z[r["kind"]] += r["bit"] << r["j"]
assert z == {"none": 16, "sham": 16, "clip": 14, "restore": 16}
n = [0, 0]
for x, y, m in product(range(16), range(16), range(32)):
    for out in (x + y, x ^ y, x | y, 15 - (x & y)):
        n[0] += out.bit_count()
        n[1] += (out & m).bit_count()
for row, ones in zip(obj("proof-results.json")["stats"], n):
    assert row["worlds"] == 32768 and row["ones"] == ones and not row["bits_wrong"]
print("PASS  lenia-carry")
