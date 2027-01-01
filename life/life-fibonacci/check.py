"""Recheck the released measurements with Python 3, from this directory."""

import csv


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


s = rows("fibpairs_samples.csv")
a = rows("fibpairs_states.csv")
assert int(s[-1]["elapsed"]) == 574619648 and len(a) == 51
t = {int(r["elapsed"]): r for r in s}
x, y = 0, 1
for i, r in enumerate(a):
    assert int(r["byte"]) == x * 16 + y
    assert (x, y) == (int(r["first"]), int(r["second"]))
    for k in range(3):
        assert int(t[int(r["first_seen"]) + k * 1048576]["byte"]) == 16 * x + y
    assert ((x, y) == (0, 1)) == (i % 24 == 0)
    x, y = y, (x + y) % 16
assert len({r["byte"] for r in a[:24]}) == 24
print("PASS  life-fibonacci")
