"""Audit recorded results using the Python standard library."""

from pathlib import Path
import json
from collections import Counter

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "tables" / "records.json").read_text())

from reproduce import verify_identity, POINT, SHAPE

verify_identity()
s = [t for r in d for t in r["swaps"]]
assert len(s) == 333
for t in s:
    p = t["p"][:]
    k = t["k"]
    a, b = p[k : k + 2]
    assert (a in POINT and b in SHAPE) or (b in POINT and a in SHAPE)
    p[k], p[k + 1] = b, a
    assert p == t["q"]
    assert abs(t["after"] - t["before"]) <= t["flip"] <= 24
f = [t for t in s if t["flip"]]
assert len(f) == 25 and len(set(t["i"] for t in f)) == 8
changes = Counter(t["after"] - t["before"] for t in s)
assert min(changes) == -23 and max(changes) == 21 and changes[0] == 308
print("Task change and frequency", sorted(changes.items()))
