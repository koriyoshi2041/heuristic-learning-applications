"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


from run import audit

d = obj("tiny/machine.json")
audit(d)
assert len(d["programs"]) == 32 and len(d["readings"]) * 32 == 3968
for i, r in enumerate(d["programs"]):
    cid = i // 16
    order = (0, 1, 3, 2) if not cid else (3, 2, 1, 0)

    def decode(v):
        return tuple((v >> k) & 1 for k in order)

    u, v, p, a = decode(i % 16)
    for state in r["values"][5::5]:
        if (u, v)[p] == 0:
            a ^= 1
        if a != cid:
            p ^= 1
        assert decode(state) == (u, v, p, a)
assert d["programs"][20]["values"][::5] == [4, 5, 6, 4]
cuts = obj("tiny/intervene.json")["programs"]
assert [4, 5, 4, 5] in [r["values"][::5] for r in cuts]
print("PASS  orbium-program")
