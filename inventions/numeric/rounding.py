"""Rebalance the nonconstant extrema after snapping c[4] to the binary64 grid.
Use the other four coefficients to cancel changes without extra operations.
"""

from fit import *
import math
import numpy as np
from decimal import Decimal


def discrete(c, p):
    ext = list(points(c, p))[1:]
    c[-1] = mp.mpf(float(c[-1]))
    for _ in range(8):

        def vec(*t):
            return tuple(err(v, [*t[:4], c[-1]], p) - (-1) ** j * t[4] for j, v in enumerate(ext))

        z = mp.findroot(vec, (*c[:4], 0), tol=mp.mpf("1e-76"))
        c[:4] = list(z)[:4]
        x = list(points(c, p))[1:]
        assert len(x) == 5
        if max(abs(a - b) for a, b in zip(x, ext)) < mp.mpf("1e-22"):
            break
        ext = x
    rounded = [mp.mpf(float(y)) for y in c]
    one = [mp.mpf(math.ulp(float(y))) for y in rounded]
    baseline = np.array([float(err(x, rounded, p)) for x in ext])
    J = np.array(
        [
            [
                float(
                    err(x, [a + (j == i) * one[i] for j, a in enumerate(rounded)], p)
                    - err(x, rounded, p)
                )
                for i in range(4)
            ]
            for x in ext
        ]
    )
    # Rounding changes c0 and c3 at similar scales, c2 is finer. A change in c1
    # compensates the cubic component. Enumerate c0 and project to the other three.
    s = np.arange(-1536, 1537)[:, None]
    r = baseline + s * J[:, 0]
    ideal = np.array([(-1) ** i * float(z[4]) for i in range(5)])
    d = (np.linalg.pinv(J[:, 1:]) @ (ideal - r).T).T
    u = np.column_stack((s, np.rint(d)))
    val = baseline + u @ J.T
    score = np.max(abs(val), axis=1)
    best = float("inf")
    for j in np.argsort(score)[:6]:
        for h in range(-2, 3):
            t = u[j].copy()
            t[2] += h
            y = [a + b * float(k) for a, b, k in zip(rounded, one, [*t, 0])]
            if not all(mp.mpf(float(f)) == f for f in y):
                continue
            b = max(abs(err(x, y, p)) for x in ext)
            if b < best:
                best = b
                chosen = y
    return [str(Decimal.from_float(float(m))) for m in chosen]


if __name__ == "__main__":
    file = root / "programs.json"
    old = [r for r in json.loads(file.read_text()) if r["name"].startswith(("ref", "fit"))]
    add = []
    for record in old:
        name = record["name"]
        p = record["p"]
        if not name.startswith("fit"):
            continue
        c = discrete(list(map(mp.mpf, record["c"])), p)
        j = name[3:]
        ref = next(t for t in old if t["name"] == "ref" + j)
        for t, s in [
            ("binaryRef", [str(Decimal.from_float(float(z))) for z in ref["c"]]),
            ("rounded", c),
        ]:
            add.append(dict(name=t + j, p=p, c=s))
            print(t + j, [round(y * 1e15, 5) for x, y in ev(list(map(mp.mpf, s)), p)])
    file.write_text(json.dumps(old + add, indent=2))
