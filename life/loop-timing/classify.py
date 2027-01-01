"""Independently compare complete states for all successful changes."""

from pathlib import Path
import csv
from micro import seed
import loader as check

p = Path(__file__).resolve().parent
table = [q[0] for q in check.rules()]


def initial(k):
    return {(x, y): v for y, row in enumerate(seed(k)) for x, v in enumerate(row) if v}


def update(a):
    points = set()
    for x, y in a:
        points.update([(x, y), (x, y + 1), (x, y - 1), (x + 1, y), (x - 1, y)])
    b = {}
    for x, y in points:
        j = (
            (a.get((x, y), 0) << 12)
            + (a.get((x, y - 1), 0) << 9)
            + (a.get((x + 1, y), 0) << 6)
            + (a.get((x, y + 1), 0) << 3)
            + a.get((x - 1, y), 0)
        )
        if table[j]:
            b[x, y] = table[j]
    return b


ref = [initial(8)]
comb = initial(6)
for i in range(151):
    ref.append(update(ref[-1]))
    comb = update(comb)
new = {q: v for q, v in ref[-1].items() if not (11 <= q[0] < 26 and 0 <= q[1] < 10)}
new.update({(x + 11, y): v for (x, y), v in initial(6).items()})
print("t,x,y,phase,full_state_at_151")
for row in csv.DictReader((p / "hits.csv").open()):
    t, x, y, v, n, r = (
        int(row[k]) for k in ["t", "x", "y", "vertical", "length", "rotate_left"]
    )
    b = ref[t].copy()
    q = [(x + i * (1 - v), y + i * v) for i in range(n)]
    for i, z in enumerate(q):
        value = ref[t].get(q[(i + r) % n], 0)
        if value:
            b[z] = value
        else:
            b.pop(z, None)
    for _ in range(t, 151):
        b = update(b)
    state = "parent_comb" if b == comb else ("child_comb" if b == new else "other")
    print(t, x, y, t % 28, state, sep=",")
