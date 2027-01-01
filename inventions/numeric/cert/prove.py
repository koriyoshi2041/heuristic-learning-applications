"""Rigorous real-arithmetic max |f(x)/2^x - 1| on [0,1] for the given family.
No floating point arithmetic is used in the enclosure, search or CSV output.
"""

from fractions import Fraction as F
from math import comb, lcm
from pathlib import Path
from functools import lru_cache
import argparse, csv, hashlib, heapq, json

ROOT = Path(__file__).resolve().parent
Q = 10**60
DEN = 10**38


def floor(x):
    return x.numerator // x.denominator


def ceil(x):
    return -floor(-x)


def number(x):
    # All values here represent integers divided by DEN.
    return (str(x // DEN) + "." + str(x % DEN).zfill(38)).rstrip("0").rstrip(".")


@lru_cache(None)
def envelope():
    # ln(2) = 2 atanh(1/3); bound the remaining positive series geometrically.
    m = 68
    s = sum(F(2, (2 * j + 1) * 3 ** (2 * j + 1)) for j in range(m))
    tail = F(2, (2 * m + 1) * 3 ** (2 * m + 1)) * F(9, 8)
    lo, hi = F(floor(Q * s), Q), F(ceil(Q * (s + tail)), Q)
    assert 0 < lo < hi < 1
    low = [Q]
    high = [Q]
    a = b = F(1)
    # Degree 34 Taylor sums, plus upper bound on the entire tail starting at 35.
    for j in range(1, 35):
        a *= lo / j
        b *= hi / j
        low.append(floor(a * Q))
        high.append(ceil(b * Q))
    high.append(ceil(Q * b * hi / 35 / (1 - hi / 36)))
    return low, high


def mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def power(a, p):
    if p not in (1, 2, 4, 8):
        raise ValueError("p must be 1, 2, 4 or 8")
    while p > 1:
        a = mul(a, a)
        p //= 2
    return a


@lru_cache(None)
def weights(n):
    # Power coefficients to Bernstein coefficients, with a common positive factor.
    choose = [comb(n, i) for i in range(n + 1)]
    k = lcm(*choose)
    return [[comb(i, j) * (k // choose[j]) for j in range(i + 1)] for i in range(n + 1)]


def bern(a, n):
    assert len(a) <= n + 1
    return [sum(x * y for x, y in zip(a, w)) for w in weights(n)]


def split(a):
    # De Casteljau at 1/2, scaled by 2**n equally for both children.
    n = len(a) - 1
    left, right = [], []
    for shift in range(n, -1, -1):
        left.append(a[0] << shift)
        right.append(a[-1] << shift)
        a = [x + y for x, y in zip(a, a[1:])]
    return left, right[::-1]


def positive(b, depth=0):
    if min(b) > 0:
        return True
    if depth > 50 or min(b[0], b[-1]) <= 0:
        return False
    return all(positive(v, depth + 1) for v in split(b))


def model(program):
    a, b, c, d, e = map(F, program["c"])
    if a <= 0:
        raise ValueError("this implementation requires c[0] > 0")
    den = [a * a, c * a, 2 * a + b, c, 1]
    num = [e * j + d * k for j, k in zip(den, [0, a, 0, 1, 0])]
    factor = lcm(*(F(x).denominator for x in den + num))
    D = [int(x * factor) for x in den]
    U = [int(x * factor) for x in num]
    if not positive(bern(D, 4)):
        raise ValueError("denominator positivity failed")
    lo, hi = envelope()
    p = program["p"]
    dp = power(D, p)
    A = [v * Q for v in power(U, p)]
    B, C = mul(dp, lo), mul(dp, hi)
    n = len(C) - 1
    return tuple(bern(x, n) for x in (A, B, C))


def upper(node):
    # For fixed x the largest absolute error lies at one of the two endpoints.
    # Each quotient at that endpoint is a convex combination of control ratios.
    A, B, C = node
    if min(B) <= 0 or min(C) <= 0:
        return None
    return max((abs(a - b) * DEN + b - 1) // b for vec in (B, C) for a, b in zip(A, vec))


def lower(node, idx):
    a, b, c = [v[idx] for v in node]
    assert 0 < b <= c
    if b <= a <= c:
        return 0
    return min(abs(a - b) * DEN // b, abs(a - c) * DEN // c)


def certify(program, digits):
    # A complete dyadic partition is maintained. Each queue member is a leaf.
    queue = []
    best = -1
    point = None

    def push(i, depth, node):
        nonlocal best, point
        for pos, j in ((0, i), (-1, i + 1)):
            bound = lower(node, pos)
            if bound > best:
                best, point = bound, F(j, 1 << depth)
        bound = upper(node)
        heapq.heappush(
            queue, (0 if bound is None else 1, 0 if bound is None else -bound, depth, i, node)
        )

    push(0, 0, model(program))
    while True:
        good, neg, depth, i, node = queue[0]
        if good and (-neg - best) * 10**digits <= best:
            break
        if depth > 120 or len(queue) > 20000:
            raise ArithmeticError(
                "Requested tolerance needs a tighter exponential enclosure or output scaling."
            )
        heapq.heappop(queue)
        left, right = zip(*(split(a) for a in node))
        push(2 * i, depth + 1, left)
        push(2 * i + 1, depth + 1, right)
    cells = sorted(((i, d) for _, _, d, i, _ in queue), key=lambda z: F(z[0], 1 << z[1]))
    return dict(
        name=program["name"],
        p=program["p"],
        lower=number(best),
        upper=number(-neg),
        x_witness=str(point),
        leaves=len(cells),
        max_depth=max(d for _, d in cells),
    ), cells


def main():
    arg = argparse.ArgumentParser()
    arg.add_argument("input", type=Path, nargs="?", default=ROOT.parent / "programs.json")
    arg.add_argument("--digits", type=int, default=13, choices=range(6, 17))
    arg.add_argument("--stem", default="bounds")
    args = arg.parse_args()
    raw = args.input.read_bytes()
    programs = json.loads(raw, parse_float=str)
    assert len(set(p["name"] for p in programs)) == len(programs) > 0
    rows = []
    proof = dict(relative_digits=args.digits, sha256=hashlib.sha256(raw).hexdigest(), cells={})
    for p in programs:
        row, cells = certify(p, args.digits)
        rows.append(row)
        proof["cells"][p["name"]] = cells
        print(row, flush=True)
    with open(ROOT / (args.stem + ".csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (ROOT / (args.stem + ".json")).write_text(json.dumps(proof, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
