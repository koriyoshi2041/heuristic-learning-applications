"""Recheck the released measurements with Python 3, from this directory."""

import csv


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


a = rows("写入/bytes.csv")
d = [r for r in a if r["probe"] == "0"]
assert len({r["byte"] for r in d}) == 256
for r in d:
    s = format(int(r["byte"]), "08b")
    assert r["fronts"] == s + s[-1] * 5 and r["trail"].startswith(s)
for group in [rows("写入/late.csv"), [r for r in a if r["probe"] != "0"]]:
    assert len({(r["byte"], r["probe"]) for r in group}) == 2048
    for r in group:
        bit = (int(r["byte"]) >> (8 - int(r["probe"]))) & 1
        assert bit == (int(r["reader_misses"]) > 0)
print("PASS  loop-byte")
