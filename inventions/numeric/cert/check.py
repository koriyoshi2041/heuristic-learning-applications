"""Independent verification of bounds.csv + bounds.json. No imports from prove.py."""

from fractions import Fraction as F
from pathlib import Path
from math import comb, factorial, lcm
from functools import lru_cache
import argparse, csv, hashlib, json

ROOT = Path(__file__).resolve().parent
K = 10**73


def up(x):
    return -((-x.numerator) // x.denominator)


def down(x):
    return x.numerator // x.denominator


def log_term(r):
    # 2*atanh(1/r). Sum two different logs instead of atanh(1/3).
    s = sum(F(2, (2 * i + 1) * r ** (2 * i + 1)) for i in range(60))
    return s, s + F(2, 121 * r**121) * F(r * r, r * r - 1)


def exp_pair():
    # ln2 = ln(3/2) + ln(4/3).
    a, b = log_term(5)
    c, d = log_term(7)
    lo = F(down((a + c) * K), K)
    hi = F(up((b + d) * K), K)
    L = [F(down(lo**i * K / factorial(i)), K) for i in range(35)]
    H = [F(up(hi**i * K / factorial(i)), K) for i in range(35)]
    H.append(F(up(hi**35 * K / (factorial(35) * (1 - hi / 36))), K))
    return L, H


EXP_LO, EXP_HI = exp_pair()


def add(a, b, k=1):
    v = [F(0)] * max(len(a), len(b))
    for i, c in enumerate(a):
        v[i] += c
    for i, c in enumerate(b):
        v[i] += k * c
    return v


def prod(a, b):
    return [
        sum(a[i] * b[n - i] for i in range(max(0, n - len(b) + 1), min(n + 1, len(a))))
        for n in range(len(a) + len(b) - 1)
    ]


def repeat(a, n):
    out = [F(1)]
    for _ in range(n):
        out = prod(out, a)
    return out


@lru_cache(None)
def choose(n):
    return [[comb(i, j) for j in range(i + 1)] for i in range(n + 1)]


def coefficients(poly, n):
    # Degree n Bernstein form via coefficients of (1+t)^n P(t/(1+t)).
    common = lcm(*(a.denominator for a in poly))
    scaled = [int(v * common) for v in poly]
    homogeneous = [
        sum(scaled[j] * comb(n - j, i - j) for j in range(min(i + 1, len(poly))))
        for i in range(n + 1)
    ]
    L = lcm(*choose(n)[n])
    return [v * (L // c) for v, c in zip(homogeneous, choose(n)[n])]


def half(b):
    # Closed-form subdivision through binomial averages.
    n = len(b) - 1
    return [sum(w * v for w, v in zip(line, b)) << (n - j) for j, line in enumerate(choose(n))]


def nonnegative(poly, n, leaves):
    def verify(b, i, d):
        if (i, d) in leaves:
            assert min(b) >= 0, (i, d)
            return
        verify(half(b), 2 * i, d + 1)
        verify(half(b[::-1])[::-1], 2 * i + 1, d + 1)

    verify(coefficients(poly, n), 0, 0)


def check(program, record, cells, tol):
    lower, upper, x = map(F, (record["lower"], record["upper"], record["x_witness"]))
    assert 0 <= lower <= upper and (upper - lower) * 10**tol <= lower
    assert 0 <= x <= 1 and int(record["p"]) == program["p"]
    leaves = set()
    t = F(0)
    for i, d in cells:
        assert 0 <= d <= 120 and 0 <= i < 2**d and F(i, 2**d) == t
        t = F(i + 1, 2**d)
        leaves.add((i, d))
    assert (
        t == 1
        and len(leaves) == int(record["leaves"])
        and max(d for i, d in leaves) == int(record["max_depth"])
    )
    a, b, c, d, e = map(F, program["c"])
    p = program["p"]
    assert a > 0 and p in (1, 2, 4, 8)
    z = [a, 0, 1]
    xz = [0] + z
    D = add(add(prod(z, z), xz, c), [0, 0, b])
    assert min(coefficients(D, 4)) > 0
    N = add([e * v for v in D], xz, d)
    Dp, Np = repeat(D, p), repeat(N, p)
    lo, hi = prod(Dp, EXP_LO), prod(Dp, EXP_HI)
    # Two signed polynomial inequalities; no quotient range bound is used.
    n = 4 * p + 35
    nonnegative(add([-v for v in Np], lo, 1 + upper), n, leaves)
    nonnegative(add(Np, hi if upper <= 1 else lo, upper - 1), n, leaves)
    if x == 0:
        f = e**p
    else:
        t = x + a / x
        f = (e + d / (c + t + b / t)) ** p

    def value(poly):
        return sum(v * x**i for i, v in enumerate(poly))

    high, low = value(EXP_HI), value(EXP_LO)
    assert f >= (1 + lower) * high or f <= (1 - lower) * (low if lower <= 1 else high) or not lower


def binary64(v):
    # Exact tie-to-even rounding for finite normal values appearing in these tables.
    v = F(v)
    if v == 0:
        return v
    exponent = abs(v).numerator.bit_length() - v.denominator.bit_length()
    if abs(v) < F(2) ** exponent:
        exponent -= 1
    assert -1022 <= exponent < 1023
    step = F(2) ** (exponent - 52)
    return round(v / step) * step


def coefficients_check(programs):
    lookup = {row["name"]: list(map(F, row["c"])) for row in programs}
    for n in ("7", "8", "9", "10"):
        if "binaryRef" + n in lookup and "ref" + n in lookup:
            assert lookup["binaryRef" + n] == [binary64(x) for x in lookup["ref" + n]]
        if "rounded" + n in lookup:
            assert lookup["rounded" + n] == [binary64(x) for x in lookup["rounded" + n]]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path, nargs="?", default=ROOT.parent / "programs.json")
    parser.add_argument("--stem", default="bounds")
    args = parser.parse_args()
    data = args.input.read_bytes()
    proofs = json.loads((ROOT / (args.stem + ".json")).read_text())
    assert proofs["sha256"] == hashlib.sha256(data).hexdigest()
    with open(ROOT / (args.stem + ".csv")) as fp:
        rows = list(csv.DictReader(fp))
    programs = json.loads(data, parse_float=str)
    coefficients_check(programs)
    assert len(programs) == len(rows) == len(proofs["cells"])
    for program, record in zip(programs, rows):
        name = program["name"]
        assert name == record["name"]
        check(program, record, proofs["cells"][name], proofs["relative_digits"])
        print(name, "verified")


if __name__ == "__main__":
    main()
