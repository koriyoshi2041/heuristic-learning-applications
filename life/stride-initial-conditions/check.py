"""Recheck the released measurements with Python 3, from this directory."""

import csv


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


for hz in ["180", "360", "720"]:
    d = [
        r
        for r in rows("angular_validate.csv")
        if r["hz"] == hz and float(r["scale"]) == 0.001
    ]
    assert len(d) == len({r["seed"] for r in d}) == 32
    assert all(float(r["base"]) < 5 < float(r["distance"]) for r in d)
    assert (
        max(
            abs(float(r[k]))
            for r in d
            for k in ("energy_error", "momentum_error", "angular_error")
        )
        < 3e-16
    )
print("PASS  stride-initial-conditions")
