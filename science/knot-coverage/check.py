"""Recalculate the headline quantities from the released tables."""

import csv, math
from statistics import mean
from pathlib import Path

here = Path(__file__).resolve().parent


def rows(k):
    with (here / "tables" / (str(k) + ".csv")).open(
        encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


d = rows("pairs")
for row in rows("candidate_sets"):
    k = row["split"]
    g = [r for r in d if r["split"] == k]
    assert len(g) == int(row["n"])

    def misses(m):
        return sum(int(r["target"]) - int(r[m]) not in (0, 2) for r in g)

    for name in ["slope", "fit_slope", "two_terms", "four"]:
        assert misses(name) == int(row[name + "_miss"])
    ref = next(
        r for r in rows("periodic") if r["split"] == k and r["model"] == "periodic4"
    )
    assert misses("periodic") == int(ref["miss"])
    result = [misses(n) for n in ("fit_slope", "two_terms", "four", "periodic")]
    assert (
        result
        == {
            "shortest": [124, 56, 17, 209],
            "high_volume": [29, 32, 33, 26],
            "low_volume": [40, 21, 23, 48],
        }[k]
    )
    print(k, len(g), result)
