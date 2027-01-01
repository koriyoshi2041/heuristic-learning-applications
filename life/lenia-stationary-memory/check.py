"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json


def records(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line]


q = records("StillStore/register.jsonl")
p = {(r["mode"], r["wait"]): r["remote"] for r in q if r["write"] == 1 and r["probe"]}
assert p["consistent", 10000] < 42 < p["standard", 200]
d = records("StillStore/cycles.jsonl")
for r in d:
    assert (r["read"] < 42) == bool(r["write"]) and r["local"] < 1
assert [r["write"] for r in d if r["mode"] == "consistent" and r["wait"] == 100] == [
    1,
    0,
    1,
]
print("PASS  lenia-stationary-memory")
