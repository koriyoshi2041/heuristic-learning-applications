"""Recheck the released measurements with Python 3, from this directory."""

from pathlib import Path
import csv
from itertools import groupby, product
import math


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def trace(name):
    # During a display transition some ports are ambiguous. Retain stable spans.
    a = rows(name + ".csv")
    seq = [
        int(k)
        for k, g in groupby(a, lambda r: r["unsigned"])
        if k and len(list(g)) >= 3
    ]
    return [v for v, _ in groupby(seq)]


assert trace("multiply") == [0, 5, 10, 15] and trace("fourth") == [0, 5, 10, 15, 20]
assert trace("fibonacci") == [0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 121]
assert (
    Path("gcd35.asm").read_text().splitlines()[2:]
    == Path("gcd48.asm").read_text().splitlines()[2:]
)
for a, b in [(48, 18), (35, 14)]:
    seq = [0]
    x, y = a, b
    while x != y:
        seq.append((x - y) % 256)
        if x > y:
            x -= y
        else:
            y -= x
    assert trace("gcd" + str(a)) == seq + [0, math.gcd(a, b)]
print("PASS  life-assembly")
