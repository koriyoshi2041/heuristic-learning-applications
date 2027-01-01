"""Decode the measured ports on all four passes and compare with a serial adder."""

from itertools import product
import json
from pathlib import Path

words = json.loads(Path("ports.json").read_text())
stats = json.loads(Path("serial-summary.json").read_text())
assert set(words) == {"".join(k) for k in product("CLH", repeat=4)}


def read(program, ci, x, y):
    pos = 4 * (256 * ci + 16 * x + y)
    return packed[program][pos : pos + 4]


packed = {p: bytes.fromhex(s) for p, s in words.items()}
assert all(len(row) == 2048 for row in packed.values())
assert stats["zmax"] < stats["threshold"] < stats["low"]
counts = 0
for p, ci, x, y in product(words, range(2), range(16), range(16)):
    c = ci
    for i, value in enumerate(read(p, ci, x, y)):
        a, b = (x >> i) & 1, (y >> i) & 1
        carry = (a + b + c) // 2
        middle = int(p[i] != "H" and not carry)
        out = int(p[i] != "L" and not middle)
        bits = [c, (a ^ b) & (1 - c), (1 - (a ^ b)) & c, carry, middle, out]
        assert value == sum(bit << j for j, bit in enumerate(bits))
        c = out
        counts += 6
assert counts == stats["samples"] == 995328 and counts // 24 == stats["cases"] == 41472
for p, expected in [("CCCC", 16), ("LCCC", 14)]:
    row = read(p, 0, 15, 1)
    assert (
        sum(int(bool(v & 6)) << i for i, v in enumerate(row)) + 16 * (row[-1] >> 5)
    ) == expected
print("PASS: 995,328 port values in 41,472 cases")
