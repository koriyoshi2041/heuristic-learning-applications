"""Recompute the reported comparisons from saved data. Only Python standard library."""

import csv
from pathlib import Path

root = Path(__file__).resolve().parent


def table(path):
    with (root / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


a = table("shared.csv")[-1]
assert [int(a[k]) for k in ("fixed_turns", "conditional_turns", "second_required")] == [
    40000,
    21703,
    1703,
]
v = table("experiments.csv")
assert all(int(row["latch_failures"]) == int(row["two_pass_failures"]) == 0 for row in v)
assert int(v[1]["one_pass_failures"]) == 5071
w = table("table.csv")
assert int(w[142]["T"]) == 9799970887217409 and int(w[143]["T"]) == 10289739326605673
assert int(w[143]["T"]) - 289739326605673 == 10**16

# Rebuild the table with the independent decimal carry condition.
registers = [41, 36, 28, 1464, 360, 15240, 1440, 40320]
turns = 0
for i, row in enumerate(w, 1):
    for parity, key in enumerate(("even_mask", "odd_mask")):
        mask = 0
        for j in range(parity, 7, 2):
            left, right = registers[j : j + 2]
            x, a = divmod(left, 10**15)
            y, b = divmod(right, 10**15)
            if (x % 10 + y % 10 == 9) and a + b >= 10**15:
                mask |= 1 << j
            registers[j] += right
        assert mask == int(row[key])
        turns += 1 + bool(mask)
    assert registers[0] == int(row["T"]) and i == int(row["x"])
assert len(w) == 10000 and turns == 21703
print("Carry shaft revolutions for 10,000 rows", 40000, turns)

print("OK")
