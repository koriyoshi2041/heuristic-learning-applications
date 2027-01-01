"""Recheck the released measurements with Python 3, from this directory."""

import csv


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


for hz, n in [(180, 128), (360, 128), (720, 125)]:
    d = [r for r in rows("mid_adapt_test.csv") if int(r["hz"]) == hz]
    assert len(d) == 128
    assert (
        sum(
            float(r["base"]) > 4 and float(r["post"]) < -1 and float(r["tail"]) < -1
            for r in d
        )
        == n
    )
    z = [r for r in rows("mid_openloop.csv") if int(r["hz"]) == hz]
    held = [int(r["success"]) for r in z if r["part"] == "1"]
    assert len(held) == 128 and sum(held) == {180: 51, 360: 71, 720: 82}[hz]
print("PASS  mid-stride")
