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

assert len(d) == 48 and [r["seed"] for r in d] == list(
    range(202701010000, 202701010048)
)
for k, n in [
    ("original", 618),
    ("early", 635),
    ("late", 576),
    ("random", 640),
    ("merged", 741),
]:
    count = sum(totals(k))
    assert count == n
    print(k, count, "of 1152")
assert (sum(x > 0 for x in gains), gains.count(0), sum(x < 0 for x in gains)) == (
    9,
    37,
    2,
)
pairs = Counter(
    (x, y)
    for r in d
    for x, y in zip(
        r["results"]["original"]["scores"], r["results"]["merged"]["scores"]
    )
)
assert pairs[0, 1] == 150 and pairs[1, 0] == 27
print("Gain in percentage points", round(100 * sum(gains) / 1152, 2))
