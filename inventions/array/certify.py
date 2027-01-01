"""Enumerate potential rivals and certify their ordering with exact arithmetic."""

from math import isqrt, comb
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess as sp
from functools import lru_cache
import json

HERE = Path(__file__).resolve().parent
X = F(93, 100)
SCALE = 10**6
LIMIT = 30100  # field = 0.030100


@lru_cache(None)
def T(n, x):
    if n == 0:
        return F(1)
    if n == 1:
        return x
    return 2 * x * T(n - 1, x) - T(n - 2, x)


@lru_cache(None)
def U(n, x):
    if n == 0:
        return F(1)
    if n == 1:
        return 2 * x
    return 2 * x * U(n - 1, x) - U(n - 2, x)


def table(radius=93, limit=LIMIT):
    # x=cos(pi*sin(theta)/2). Real and imaginary parts truncated
    # on a scale of one million. The error in each component is <= S.
    ix = [radius, 17, 70, 35, 87, 52, 5, 80, 26, 61]
    ix += sorted(set(range(radius + 1)) - set(ix))
    lines = [f"{len(ix)} {limit + 2}"]
    for k in ix:
        x = F(k, 100)
        c = []
        d = []
        for j in range(15, 0, -2):
            a, b = SCALE * T(j, x), SCALE * U(j - 1, x)
            c.append(a // 1)
            d.append((1 if b >= 0 else -1) * isqrt((b * b * (1 - x * x)) // 1))
        lines.append(" ".join(map(str, c + d)))
    return "\n".join(lines) + "\n"


def enumerate_all(radius=93, limit=LIMIT):
    with TemporaryDirectory(dir=HERE) as td:
        exe = Path(td) / "exhaust"
        sp.run(["c++", "-O3", "-std=c++17", str(HERE / "exhaust.cpp"), "-o", str(exe)], check=True)
        p = sp.run([exe], input=table(radius, limit), capture_output=True, check=True, text=True)
    print(p.stderr)
    return sorted(p.stdout.splitlines()), p.stderr.strip()


def power_coeffs(w):
    # |sum_j w[j] exp(2 i j t)|² = sum_l r_l T_{2l}(cos t).
    r = [sum(a * b for a, b in zip(w, w[l:])) * (1 + (l > 0)) for l in range(16)]
    z = [0] * 31
    p, q = [1] + [0] * 30, [0, 1] + [0] * 29
    for k in range(31):
        if k % 2 == 0:
            z = [v + u * r[k // 2] for v, u in zip(z, p)]
        p, q = q, [2 * a - b for a, b in zip([0] + q[:-1], p)]
    return tuple(z)


def bernstein(w, endpoint):
    # Bernstein control ordinates of normalized power over x in [0, X].
    c = power_coeffs(w)
    a = [endpoint**j * v / (sum(w) ** 2 * comb(30, j)) for j, v in enumerate(c)]
    return [sum(comb(i, j) * a[j] for j in range(i + 1)) for i in range(31)]


def split(b):
    left = []
    right = []
    while b:
        left.append(b[0])
        right.append(b[-1])
        b = [(x + y) / 2 for x, y in zip(b, b[1:])]
    return left, right[::-1]


def enclose(w, endpoint=X):
    # The curve is inside the convex hull of its Bernstein ordinates.
    b = bernstein(w, endpoint)
    stack = [b]
    lo = max(b[0], b[-1])
    delta = F(1, 10**13)
    steps = 0
    while stack:
        b = stack.pop()
        if max(b) <= lo + delta:
            continue
        l, r = split(b)
        lo = max(lo, l[-1])
        stack.extend([l, r])
        steps += 1
        assert steps < 5000
    return lo, lo + delta, steps


def certify():
    survivors, stats = enumerate_all()
    result = {}
    memo = {}
    bounds = {}
    for s in survivors:
        w = tuple(map(int, s))
        key = power_coeffs(w)
        if key not in memo:
            memo[key] = enclose(w)
        a, b, k = memo[key]
        bounds[s] = a, b, key
        result[s] = dict(lower=str(a), upper=str(b), splits=k, power_mid=float((a + b) / 2))
    groups = {}
    for name, test in [
        ("symmetric", lambda s: s == s[::-1]),
        ("all_on", lambda s: "0" not in s),
        ("free", lambda s: True),
    ]:
        group = [s for s in survivors if test(s)]
        best = min(group, key=lambda s: bounds[s][1])
        _, hi, key = bounds[best]
        assert hi < F(LIMIT, SCALE) ** 2
        assert all(k == key or lo > hi for s in group for lo, _, k in [bounds[s]])
        groups[name] = [s for s in group if bounds[s][2] == key]
    report = dict(
        limit=LIMIT, scale=SCALE, x_end=str(X), stats=stats, survivors=result, winners=groups
    )
    # Stronger result for the free design over a continuous interval.
    # The smallest stop region supplies a lower bound for all larger regions.
    narrow, stats2 = enumerate_all(90, 22700)
    assert narrow == groups["free"]
    assert all(s.strip("0") != s.strip("0")[::-1] or s == s[::-1] for s in survivors)
    a, b, k = enclose(tuple(map(int, narrow[0])), F(94, 100))
    assert b < F(22700, SCALE) ** 2
    report["interval"] = dict(
        x_min="9/10",
        x_max="47/50",
        limit=22700,
        stats=stats2,
        survivors=narrow,
        lower_at_max=str(a),
        upper_at_max=str(b),
        splits=k,
    )
    print(groups)
    (HERE / "certificate.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    certify()
