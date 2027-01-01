"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json
from collections import Counter


def records(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line]


q = [r for r in records("output/physical.jsonl") if r["trial"] >= 0]
assert len(q) == 1024
errors = Counter()
for r in q:
    a, b, c = map(int, r["key"])
    errors[r["trial"]] += r["out"] != (c and not (a and b))
assert sum(errors.values()) == 4 and list(errors.values()).count(0) == 124
z = [r for r in records("output/intervene-full.jsonl") if r["trial"] >= 0]
assert len(z) == 128 and sum(r["out"] for r in z) == 4
assert all(r["remove"] == r["shift"] == 1 and r["allAB"] == r["out"] for r in z)
assert sum(r["restore"] == r["out"] for r in z) == 125
print("PASS  lenia-deflection")
