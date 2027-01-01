"""Fixed-axis Jansen linkage. Lengths in mm, angles in degrees. Positive y is up."""

import numpy as np, csv, json
from pathlib import Path

here = Path(__file__).resolve().parent
original = np.array([38, 7.8, 41.5, 39.3, 40.1, 55.8, 39.4, 36.7, 65.7, 49, 50, 61.9])


def mechanism(x, deg):
    a, l, b, c, d, e, f, g, h, i, j, k = x
    margins = []

    def meet(p, r, q, s, branch):
        v = q - p
        L = abs(v) ** 2
        co = (r * r + s * s - L) / (2 * r * s)
        margins.append(1 - co * co)
        return (
            p
            + v
            * ((L + r * r - s * s) * 0.5 + branch * 1j * r * s * np.sqrt(np.maximum(0, 1 - co**2)))
            / L
        )

    Z = 15 * np.exp(1j * np.radians(deg))
    Y = Z * 0 - a - 1j * l
    X = meet(Z, j, Y, b, -1)
    W = meet(Z, k, Y, c, 1)
    V = meet(Y, d, X, e, 1)
    U = meet(V, f, W, g, -1)
    T = meet(W, i, U, h, 1)
    return np.array([Z * 0, Y, Z, X, W, V, U, T]), np.array(margins)


def planex(x, n=72):
    u = np.arange(n) * 360 / n
    pts, c = mechanism(x, u)
    p = pts[-1]
    stance = p.imag < p.imag.min() + 1
    joins = np.flatnonzero(stance & ~np.roll(stance, 1))
    index = (np.arange(n) - joins[0]) % n if len(joins) else np.arange(n)
    ix = np.argsort(index)
    ix = ix[stance[ix]]
    y = p[ix]
    return [
        len(ix),
        len(joins),
        int(u[ix[0]]),
        int(u[ix[-1]]),
        np.ptp(y.real),
        np.ptp(p.imag),
        np.ptp(y.real - np.linspace(y[0].real, y[-1].real, len(y))),
        np.ptp(y.imag),
        float(np.min(c)),
        y[-1].real - y[0].real,
    ]


def reference():
    for r in csv.DictReader(open(here / "precedents.csv")):
        yield r["name"], np.array([float(r[k]) for k in "albcdefghijk"])


if __name__ == "__main__":
    for name, x in [("Jansen", original), *reference()]:
        print(name, np.round(planex(x), 4))
