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


def match(r):
    err = max(abs(float(r[k]) / float(r["reference_" + k]) - 1) for k in ("nd", "ns"))
    sign = -1 if r["source"].startswith("COHA") else 1
    s = sign * float(r["s"])
    assert abs(s - float(r["aligned_s"])) < 1e-9
    return err < 0.01 and abs(s - float(r["reference_s"])) <= 0.0005


counts = []
for file, n, a, b in [("mesh-full", 226, 163, 226), ("mesh40-full", 89, 66, 87)]:
    d = rows(file)
    for k, expected in [("default", a), ("coarse", b)]:
        g = [r for r in d if r["mesh"] == k]
        assert len(g) == len(set((r["word"], r["source"]) for r in g)) == n
        hit = sum(map(match, g))
        assert hit == expected, (file, k, hit)
        if k == "coarse":
            assert all(match(r) or r["word"].split("_")[0] == "wet" for r in g)
        print(file, k, hit, n)
        counts.append(hit)
assert counts[0] + counts[2] == 229 and counts[1] + counts[3] == 313
d = rows("endcheck")
files = sorted({r["data"] for r in d})
assert len(files) == 7
for source in files:
    for reader in ("author", "guarded"):
        a, b = sorted(
            [r for r in d if r["data"] == source and r["reader"] == reader],
            key=lambda r: r["added_newline"],
        )
        assert a["raw_count"] == a["read_count"]
        assert int(b["read_count"]) - int(a["read_count"]) == int(reader == "author")
        if reader == "guarded":
            assert all(a[k] == b[k] for k in ("nd", "ns", "s"))
        elif source.endswith("40"):
            assert a["match"] == "False" and b["match"] == "True"
            print(source, a["word"], a["ns"], b["ns"], b["paper_ns"])
