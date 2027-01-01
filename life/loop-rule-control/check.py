"""Verify paired controls under both neighborhood completion rules."""

import csv
from itertools import product

with open("results.csv", newline="", encoding="utf8") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 52
for rule, edit in product(["golly", "clear"], ["0", "1"]):
    d = [r for r in rows if r["rule"] == rule and r["edit"] == edit]
    assert [int(r["step"]) for r in d] == [151 * i for i in range(1, 14)]
    target = ("150", "144") if edit == "0" else ("144", "150")
    assert all((r["match_orig"], r["match_comb"]) == target for r in d)
    if edit == "1":
        assert d[0]["outside_diffs_at_151"] == "0"
        assert all(
            (
                r["first_nonempty_default_input_t"],
                r["first_x"],
                r["first_y"],
                r["first_CNESW"],
            )
            == ("287", "19", "1", "52210")
            for r in d[1:]
        )
        assert int(d[-1]["pillar_height_x19"]) == {"golly": 838, "clear": 0}[rule]
        print(
            rule, "13/13 exact copies, final pillar height", d[-1]["pillar_height_x19"]
        )
print("PASS: all 52 front observations")
