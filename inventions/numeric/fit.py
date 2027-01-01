"""Continuous relative minimax refit. Variables and signs match the actual straight-line programs."""

from mpmath import mp
import json, csv
from pathlib import Path

root = Path(__file__).resolve().parent
mp.dps = 90
originals = [
    [
        "90.500418999822784",
        "237.4188094069423",
        "-31.36503547149854",
        "62.73011283808836",
        "0.9999999991613342",
    ],
    [
        "361.59742194279426",
        "947.16279416218413",
        "-62.660057097633249",
        "125.32011684077629",
        "0.99999999999334788",
    ],
    [
        "1445.9842709817003",
        "3786.1251186399709",
        "-125.28498998901401",
        "-250.56998014383566",
        "-0.99999999999994771",
    ],
    [
        "5783.5330096027765",
        "15141.981176922711",
        "-250.55247494972059",
        "501.10494991027866",
        "0.99999999999999956",
    ],
]


def val(x, c, p):
    a, b, d, f, g = c
    t = x * x + a
    return (g + f * x * t / (t * t + b * x * x + d * x * t)) ** p


def diff(x, c, p):
    a, b, d, f, g = c
    t = x * x + a
    u = x * t
    v = t * t + b * x * x + d * u
    return (
        p
        * f
        * ((3 * x * x + a) * v - u * (4 * x * t + 2 * b * x + d * (3 * x * x + a)))
        / (v * (v * g + f * u))
        - mp.ln2
    )


def err(x, c, p):
    return val(x, c, p) * mp.exp(-mp.ln2 * x) - 1


def points(c, p, N=200):
    z = mp.mpf("0")
    t = diff(z, c, p)
    yield z
    for i in range(1, N + 1):
        y = mp.mpf(i) / N
        v = diff(y, c, p)
        if v * t < 0:
            yield mp.findroot(lambda s: diff(s, c, p), (z, y), tol=mp.mpf("1e-76"))
        t = v
        z = y
    yield mp.mpf(1)


def exchange(c, p):
    x = [(1 - mp.cos(mp.pi * i / 5)) / 2 for i in range(6)]
    for _ in range(14):

        def residual(*z):
            return tuple(err(t, z[:-1], p) - (-1) ** i * z[-1] for i, t in enumerate(x))

        r = mp.findroot(residual, (*c, 0), tol=mp.mpf("1e-78"), maxsteps=30)
        c = list(r)[:-1]
        u = list(points(c, p))
        if len(u) != 6:
            raise ValueError(u)
        if max(abs(a - b) for a, b in zip(x, u)) < mp.mpf("1e-26"):
            break
        x = u
    return c


def ev(c, p):
    a = list(points(c, p))
    return [(float(x), float(err(x, c, p))) for x in a]


if __name__ == "__main__":
    out = []
    pts = []
    for j, s in enumerate(originals):
        n = j + 7
        p = 2**j
        c = [mp.mpf(x) for x in s]
        for name, coef in [("ref", s), ("fit", [mp.nstr(v, 55) for v in exchange(c, p)])]:
            z = ev(list(map(mp.mpf, coef)), p)
            print(name, n, z)
            pts += [[name + str(n), x, y] for x, y in z]
            out.append(dict(name=name + str(n), p=p, c=coef))
    (root / "programs.json").write_text(json.dumps(out, indent=2))
    with open(root / "peaks.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(["program", "x", "signed_relative_error"])
        w.writerows(pts)
