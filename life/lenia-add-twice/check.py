"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import json
from itertools import groupby, product


def obj(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


d = obj("combined.json")
word, normal, donor, changed = [
    bytes.fromhex(d[k]) for k in ("word", "result", "donor", "test")
]
assert len(normal) == len(changed) == 4096
for i, (x, y, z) in enumerate(product(range(16), repeat=3)):
    assert word[i] == x + y and donor[i] == 30 - x - y
    assert normal[i] == x + y + z and changed[i] == donor[i] + z
assert sum(x != y for x, y in zip(normal, changed)) == 3840
print("PASS  lenia-add-twice")
