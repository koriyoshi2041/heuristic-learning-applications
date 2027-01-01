"""Recheck the released measurements with Python 3, from this directory."""

import csv


def rows(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


from life import read, evolve, groups, is_glider, norm, delta, step

for name, base, n, t, p, count in [
    ("orion31", 339, 31, 241, 4, 32),
    ("c3-16", 134, 16, 96, 3, 25),
    ("may13-31", 413, 31, 311, 4, 32),
    ("may13-54", 873, 54, 611, 4, 32),
]:
    assert (
        min(
            int(r["first_target"])
            for r in rows("fixed.csv")
            if r["source"] == name and r["first_target"] != "fail"
        )
        == base
    )
    start = read(name + "-launch")
    parts = list(groups(start))
    assert len(parts) == n and all(map(is_glider, parts))
    prior = evolve(start, t - 1)
    ship = step(prior)
    assert len(ship) == count and norm(ship) == norm(evolve(ship, p))
    assert delta(ship, evolve(ship, p)) == (1, -1 if p == 4 else 0)
    assert len(prior) != count
print("PASS  glider-schedules")
