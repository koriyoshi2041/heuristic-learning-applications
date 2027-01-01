"""Exact integer synthesis. All lengths in module units unless specified."""

from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations_with_replacement as comb, permutations
from math import prod, acos, sin, cos, pi, isqrt, sqrt
from pathlib import Path
import json, csv

P = F(2657753, 90000)
prime = 379679
assert all(prime % i for i in range(2, isqrt(prime) + 1)) and 7 * prime == P.numerator
R = range(18, 121)


def fixed(k, lo=18, hi=120):
    # Exhaust both sides of the optimum for each possible product of drivers.
    m = {}
    for g in comb(range(lo, hi + 1), k):
        m.setdefault(prod(g), g)
    vals = sorted(m)
    p, q = P.as_integer_ratio()
    best = F(1)
    for a in vals:
        j = bisect_left(vals, (p * a + q - 1) // q)
        for i in [j - 1, j]:
            if 0 <= i < len(vals):
                b = vals[i]
                gap = abs(q * b - p * a)
                if gap * best.denominator < best.numerator * b * q:
                    best = F(gap, b * q)
                    case = (a, b)
        if j == len(vals):
            break
    a, b = case
    return dict(
        k=k,
        min=lo,
        max=hi,
        count=len(m),
        drivers=m[a],
        wheels=m[b],
        period=str(F(b, a)),
        seconds=float((F(b, a) - P) * 86400),
        days_per_year=float(best * F(3652425, 10000)),
    )


def exact():
    # D = product of three drivers relative to carrier, N = product of driven wheels.
    m = defaultdict(list)
    for g in comb(R, 3):
        m[prod(g)].append(g)
    for k in range(1, 1 + 2 * max(R) ** 3 // prime):
        for a in R:  # fixed-axis driven wheel
            for b in R:  # day wheel
                D, r = divmod(P.denominator * k * a, 7 * b)
                if r:
                    continue
                N = k * prime - D
                if N in m and D in m:
                    assert F(a * (N + D), b * D) == P
                    for d in m[D]:
                        for n in m[N]:
                            yield (max(*d, *n, a, b), sum(d + n) + a + b, k, a, b, d, n)


def geometry(d, n):
    # axes O,A,B. Three axial layers: O1/A1, A2/B2, B3/O3.
    u, v, w = ((a + b) / 2 for a, b in zip(d, n))
    if not abs(u - w) < v < u + w:
        return
    # keep a central hub clear to radius 5m and pivot pins to radius 3m
    clear = min(
        w - d[0] / 2 - 1 - 3,
        v - n[0] / 2 - 1 - 3,
        u - d[1] / 2 - 1 - 5,
        w - n[1] / 2 - 1 - 5,
        v - d[2] / 2 - 1 - 3,
        u - n[2] / 2 - 1 - 3,
    )
    if clear < 2.5:
        return
    radius = max(u + max(n[0], d[1]) / 2 + 1, w + max(n[1], d[2]) / 2 + 1)
    ang = acos((u * u + w * w - v * v) / (2 * u * w))
    return dict(
        radius=radius,
        clear=clear,
        O=[0, 0],
        A=[u, 0],
        B=[w * cos(ang), w * sin(ang)],
        sides=[u, v, w],
    )


def contact(a, b):
    phi = pi / 9
    return (
        sqrt((a + 2) ** 2 - (a * cos(phi)) ** 2)
        + sqrt((b + 2) ** 2 - (b * cos(phi)) ** 2)
        - (a + b) * sin(phi)
    ) / (2 * pi * cos(phi))


def layout():
    all_exact = sorted(exact())
    plans = []
    for largest, total, k, a, b, ds, ns in all_exact:
        for d in sorted(set(permutations(ds))):
            for n in sorted(set(permutations(ns))):
                geo = geometry(d, n)
                if geo:
                    contacts = [contact(b, a)] + [contact(x, y) for x, y in zip(d, n)]
                    plans.append(
                        dict(
                            largest=largest,
                            total=total,
                            a=a,
                            b=b,
                            d=d,
                            n=n,
                            **geo,
                            contacts=contacts,
                        )
                    )
    plans.sort(
        key=lambda x: (x["largest"], x["radius"], x["total"], -x["clear"], -min(x["contacts"]))
    )
    with open("exact.csv", "w") as f:
        w = csv.writer(f)
        w.writerow("largest total multiplier wheel driver d1 d2 d3 n1 n2 n3".split())
        for mx, s, k, a, b, d, n in all_exact:
            w.writerow([mx, s, k, a, b, *d, *n])
    g = plans[0]
    g.update(exact_sets=len(all_exact), feasible_orders=len(plans))
    Path("geometry.json").write_text(json.dumps(g, indent=2) + "\n")
    return g


def speeds(g):
    d, n, a, b = map(g.get, ["d", "n", "a", "b"])
    # Actual sun is opposite to day shaft. Set day shaft speed to −1 rev/day.
    sun = F(b, a)
    arm = sun * prod(d) / (prod(d) + prod(n))
    A = arm - (sun - arm) * d[0] / n[0]
    B = arm - (A - arm) * d[1] / n[1]
    assert arm == 1 / P and (B - arm) * d[2] == arm * n[2]
    return [F(-1), sun, A, B, F(0), arm]


if __name__ == "__main__":
    g = layout()
    print(g, speeds(g))
    baselines = [fixed(2), fixed(3), fixed(4, 18, 103), fixed(4)]
    print(baselines)
    Path("fixed.json").write_text(json.dumps(baselines, indent=2) + "\n")
