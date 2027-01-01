"""Recheck the released measurements with Python 3, from this directory."""

import csv


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


d = rows("trigger_final.csv")
for cond in ["fixed", "random", "late"]:
    counts = []
    for stim in ["plus", "blank", "minus"]:
        v = [r for r in d if r["condition"] == cond and r["first"] == stim]
        assert len({r["start"] for r in v}) == len(v) == 64
        for r in v:
            assert int(r["alive"]) == (
                40 <= float(r["mass100"]) <= 110 and float(r["dist32"]) > 10
            )
        counts.append(sum(int(r["alive"]) for r in v))
    print(cond, counts)
    if cond == "fixed":
        assert counts == [64, 2, 0]
print("PASS  orbium-pulses")
