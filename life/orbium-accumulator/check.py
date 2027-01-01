"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


from run import audit

d = obj("long.json")
audit(d)
assert d["last"] == 438448 and len(d["readings"]) == 132
assert len(d["programs"]) == 256
for i, z in enumerate(d["programs"]):
    assert len(z["code"]) == 16
    bits = [int(r[i] > 42.704824790876586) for r in d["readings"]]
    state = bits[:128:2] + bits[128:]
    assert bits[1:128:2] == z["carry"]
    assert [sum(state[h + j] << j for j in range(4)) for h in range(0, 68, 4)] == z[
        "values"
    ]
assert d["programs"][0]["values"] == list(range(16)) + [0]
print("PASS  orbium-accumulator")
