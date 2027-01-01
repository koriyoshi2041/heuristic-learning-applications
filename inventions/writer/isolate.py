"""Separate changes in clock, smoothing and roller compensation. Evaluate on new phases."""

from machine import *
from itertools import product

rows = []
for l, q in targets():
    for slow, filtering, compensate in product([0, 1], repeat=3):
        p, down = clock(q, N * 8, "slow" if slow else "linear")
        sm = gauss(p, 1.9 * 8, axis=0, mode="wrap") if filtering else p
        r = envelope(sm + BASE) if compensate else BASE + sm[::8] - R
        y = contact(np.round(r, 5), 4, R, 0.125)
        rows.append(
            dict(
                letter=l,
                slow=slow,
                smoothing=filtering,
                envelope=compensate,
                **metrics(p[1::2], y, down[1::2]),
            )
        )
with open("isolate.csv", "w") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
for args in product([0, 1], repeat=3):
    sample = [r for r in rows if (r["slow"], r["smoothing"], r["envelope"]) == args]
    print(
        args,
        np.mean([r["rms"] for r in sample]),
        max(r["peak"] for r in sample),
        max(r["angle"] for r in sample),
    )
