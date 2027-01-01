"""Dense, held-out angle grid. Only the stored downstroke is used."""

from explore import *
import csv

rows = []
sets = {"public": data, "main": dict(np.load("novel.npz")), "compact": dict(np.load("compact.npz"))}
for l in targets:
    if l == "E":
        continue
    for name, D in sets.items():
        if name == "compact" and l != "K":
            continue
        a, x, b, t = read(l, D)
        assert np.array_equal(a, data[l + "_A"]) and np.array_equal(b, data[l + "_node_types"])
        z = run(l, D, 12013)[-1]
        closed = l in "ABDOQP"
        truth = sample(target(l), closed)
        trace = sample(z, closed)
        longest = (
            np.linalg.norm((x[:, None] - x)[a == 1], axis=-1).max()
            * rms(truth - truth.mean())
            / rms(trace - trace.mean())
        )
        rows.append(
            dict(
                letter=l,
                version=name,
                longest_mm=longest,
                **metrics(*aligned(truth, trace, closed)),
            )
        )
with open("dense.csv", "w") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
for name in sets:
    a = [r for r in rows if r["version"] == name]
    print(
        name,
        len(a),
        np.mean([r["ordered_RMS_mm"] for r in a]),
        [r for r in a if r["letter"] == "K"],
    )
