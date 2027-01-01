"""Reconcile the exhaustive search and sparse-field classifications."""

import csv
from collections import Counter


def rows(name):
    with open(name, newline="", encoding="utf8") as stream:
        return list(csv.DictReader(stream))


counts = rows("totals.csv")
assert [int(r["length"]) for r in counts] == list(range(1, 7))
assert int(counts[0]["trials"]) == 26 * 10 * 151 * 7 == 274820
assert int(counts[0]["original"]) == 44388
assert all(int(r[k]) == 0 for r in counts for k in ("one", "two", "line"))
assert all(int(r["comb"]) == 0 for r in counts[:-1])
assert int(counts[-1]["trials"]) == 8260

hits = rows("hits.csv")
classified = rows("classified.csv")
assert len(hits) == len(classified) == int(counts[-1]["comb"]) == 62
keys = lambda r: tuple(int(r[k]) for k in ["t", "x", "y"])
ref = {keys(r): r for r in classified}
assert len(ref) == len({keys(r) for r in hits}) == 62
times = {"parent_comb": [], "child_comb": []}
for h in hits:
    t, x, y = keys(h)
    c = ref[t, x, y]
    assert t % 28 == int(c["phase"])
    assert int(h["length"]) == int(h["variant"]) == 6
    assert int(h["rotate_left"]) in (-1, 1)
    assert 0 <= t <= 150 and 0 <= x < 26 and 0 <= y < 10
    assert x + (1 - int(h["vertical"])) * 5 < 26 and y + int(h["vertical"]) * 5 < 10
    k = c["full_state_at_151"]
    assert int(h["outside"]) == {"parent_comb": 39, "child_comb": 0}[k]
    times[k].append(t)
assert [(len(z), min(z), max(z)) for z in times.values()] == [
    (42, 2, 102),
    (20, 108, 148),
]
assert ref[110, 11, 8]["full_state_at_151"] == "child_comb"
extra = {r["test"]: (int(r["hits"]), int(r["trials"])) for r in rows("special.csv")}
assert extra == {
    "single_site_self_copy": (0, 150 * 7),
    "nonempty_subsets_comb": (1, 2**6 - 1),
}
print("PASS: 62/8260 successful six-cell rotations, 20 changed only the child")
