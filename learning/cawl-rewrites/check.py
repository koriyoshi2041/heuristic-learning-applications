"""Audit recorded results using the Python standard library."""

from pathlib import Path
import json
from collections import Counter

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "tables" / "records.json").read_text())


def summary(record):
    scores = record["scores"]
    assert len(scores) == 24 and all(i in (0, 1) for i in scores)
    if "queries" in record:
        assert [t[-1] for t in record["queries"]] == scores
    if "hits" in record:
        assert record["hits"] == sum(scores)
    assert len(record["n"]) == 5 and record["n"][0] == 24
    return sum(scores)


def totals(name):
    return [summary(r["results"][name]) for r in d]


assert len({r["key"] for r in d}) == len(d)
before = totals("original")
after = totals("merged")
gains = [b - a for a, b in zip(before, after)]

assert len(d) == 24
for k, n in [("original", 303), ("early", 314), ("late", 303), ("merged", 363)]:
    count = sum(totals(k))
    assert count == n
    print(k, count, "of 576")
assert sum(x > 0 for x in gains) == 4 and min(gains) == 0
assert all(
    a <= b
    for r in d
    for a, b in zip(
        r["results"]["original"]["scores"], r["results"]["merged"]["scores"]
    )
)
assert (
    sum(r["results"]["early"]["scores"] != r["results"]["late"]["scores"] for r in d)
    == 5
)
