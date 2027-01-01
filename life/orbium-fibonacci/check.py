"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


from run import audit

d = obj("Fib/fib.json")
audit(d)
assert d["last"] == 1433136 and len(d["readings"]) * 16 == 6976


def pair(x):
    return [2 * (x & 1) + (x >> 1 & 1), 2 * (x >> 2 & 1) + (x >> 3)]


pairs = obj("Fib/pairs.json")
assert len(d["programs"]) == len(pairs) == 16
for i, z in enumerate(d["programs"]):
    seq = [pair(n) for n in z["values"][::9]]
    assert len(seq) == 7 and seq == pairs[i] and seq[0] == seq[-1] == pair(i)
    for (a, b), nxt in zip(seq, seq[1:]):
        assert nxt == [b, (a + b) % 4]
print("PASS  orbium-fibonacci")
