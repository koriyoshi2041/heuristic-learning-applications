"""Run the repository's path solver and save the complete 16-bit recurrence as a CSV."""

from pathlib import Path
import sys, json, csv

base = Path(__file__).resolve().parent
default = base.parent
repo = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else default
sys.path.insert(0, str(repo))
from machine import certify, layout, Field, initial, signature

certify()
g = layout(16, 3)
assert json.loads(json.dumps(g)) == json.loads((repo / "field16x8.json").read_text())
reference = json.loads((repo / "cycle16x8.json").read_text())
n = reference["instructions"]
cpu = Field(g)
origin = initial(16, 0, 1, [3] * 8)
s = origin
chosen = {i: [a, b, p] for i, a, b, p in reference["selected"]}
with (base / "registers.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["instruction", "A", "B", "address"])
    for i in range(n + 1):
        a, b, p = signature(s)
        assert (s == origin) == (i == 0 or i == n)
        if i in chosen:
            assert [a, b, p] == chosen[i]
        w.writerow([i, a, b, p])
        if i % 8192 == 0:
            print(i, a, b, p, flush=True)
        if i == n:
            break
        s = cpu.word(s)
        assert s == initial(16, b, (a + b) & 65535, [3] * 8, (p + 1) % 8)
print("Verified complete recurrence", n, 16 * g["tick"] * n)
