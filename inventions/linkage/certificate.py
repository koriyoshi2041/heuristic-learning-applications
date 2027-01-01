"""Exact certificate for the compact symmetric Hoeken design, 120°.
Run python3 certificate.py (standard library only, assertions enabled).
See 证明.md for the reduction from geometry to signs of two polynomials.
"""

from fractions import Fraction as Q


# Exact tower Q < Q[sqrt(5)] < Q[sqrt(5), sqrt(R)].
def sgn(a):
    return int(a > 0) - int(a < 0)


class Quad:
    def __init__(self, a=0, b=0):
        self.a, self.b = Q(a), Q(b)

    def __add__(self, o):
        if not isinstance(o, Quad):
            o = Quad(o)
        return Quad(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self):
        return Quad(-self.a, -self.b)

    def __sub__(self, o):
        return self + (-o)

    def __mul__(self, o):
        if not isinstance(o, Quad):
            o = Quad(o)
        return Quad(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def sign(self):
        a, b = self.a, self.b
        if a * b >= 0:
            return sgn(a + b)
        return sgn(a) * sgn(a * a - 5 * b * b)


R = Quad(Q(64, 11), Q(96, 55))


class Field:
    def __init__(self, a=0, b=0):
        self.a, self.b = Quad() + a, Quad() + b

    def __add__(self, o):
        if not isinstance(o, Field):
            o = Field(o)
        return Field(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self):
        return Field(-self.a, -self.b)

    def __sub__(self, o):
        return self + (-o)

    def __rsub__(self, o):
        return -self + o

    def __mul__(self, o):
        if not isinstance(o, Field):
            o = Field(o)
        return Field(self.a * o.a + R * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def sign(self):
        a, b = self.a, self.b
        u, v = a.sign(), b.sign()
        if u * v >= 0:
            return sgn(u + v)
        return u * (a * a - R * b * b).sign()


# Constant coefficient first.
class Poly(list):
    def __add__(self, o):
        if not isinstance(o, Poly):
            o = Poly([Field() + o])
        out = Poly([Field()] * max(len(self), len(o)))
        for p in (self, o):
            for i, c in enumerate(p):
                out[i] = out[i] + c
        return out

    __radd__ = __add__

    def __neg__(self):
        return Poly([-c for c in self])

    def __sub__(self, o):
        return self + (-o)

    def __mul__(self, o):
        if not isinstance(o, Poly):
            return Poly([c * o for c in self])
        out = Poly([Field()] * (len(self) + len(o) - 1))
        for i, a in enumerate(self):
            for j, b in enumerate(o):
                out[i + j] = out[i + j] + a * b
        return out

    __rmul__ = __mul__

    def __pow__(self, n):
        out = Poly([Field(1)])
        for _ in range(n):
            out = out * self
        return out

    def eval_at(self, x):
        val = Field()
        for v in reversed(self):
            val = val * x + v
        return val

    def signs_on(self, lo, hi):
        # (1+t)^n P((lo+hi*t)/(1+t)), t >= 0. Check both endpoints.
        n = len(self) - 1
        v = Poly([Field()])
        q = Poly([lo, hi])
        den = Poly([Field(1), Field(1)])
        for j, c in enumerate(self):
            v = v + (q**j) * (den ** (n - j)) * c
        assert len(v) == n + 1
        return "".join({1: "+", 0: "0", -1: "-"}[x.sign()] for x in v)


def main():
    if not __debug__:
        raise RuntimeError("Use python3 without -O")
    a = Field(Q(1, 2))
    e = Field(1)
    G = Field(Quad(Q(3, 2), Q(1, 2)))
    b = G - 2
    d = G - Q(7, 4)
    w = G + a - Field(0, 1)
    assert R.sign() == 1 and w.sign() == 1 and (w - Q(1, 1000)).sign() == -1
    assert (b - Q(61, 100)).sign() == 1 and (d - b).sign() == 1 and (e - d).sign() == 1
    g = Poly([Field(), Field(1)])

    def q(x):
        return g * g + g * (2 * x) + 1

    # Candidate: each claimed squared-height residual factors over the whole interval.
    u = g  # here the polynomial indeterminate is the cosine u, with G fixed

    def QG(c):
        return 1 + G * G + 2 * G * c

    k = (3 * G - 1) * (3 * G - 1)
    for end, inside, level in ((a, d, G + a), (e, b, Field(0, 1))):
        qg = u * (2 * G) + 1 + G * G
        res = (u + G) ** 2 * (-qg + k) * QG(a) - qg * (k - QG(a)) * level * level
        target = (u - end) * (u - inside) ** 2 * (-2 * G) * QG(a)
        assert all(x.sign() == 0 for x in (res - target))
    print("Both continuous height bounds factor exactly.")
    for h, lo, hi, side in [
        (e, Field(1), G, "left"),
        (b, G, Field(4), "right"),
        (b, Field(Q(26245, 10000)), Field(Q(26255, 10000)), "rounding"),
    ]:
        if side == "rounding":
            w = Field(Q(168, 1000000))
        D = (g + h) ** 2 * (h - a)
        M = q(a) * (g + h) ** 2 - q(h) * (g + a - w) ** 2

        def N(c):
            return (g + c) ** 2 * (q(a) * D - M * (c - a))

        X = N(d) * q(b)
        Y = N(b) * q(d)
        Z = D * q(d) * q(b)
        P = X - Y - Z * w * w
        T = P**2 - Y * Z * 4 * w * w
        ps = P.signs_on(lo, hi)
        ts = T.signs_on(lo, hi)
        assert set(ps) == {"+"}
        expect = "+" * (len(ts) - 1)
        if side == "rounding":
            assert set(ts) == {"+"}
        else:
            assert ts == (expect + "0" if side == "left" else "0" + expect)
        print(side, "P", ps, "T", ts)
    print("Certified: 1 < g <= 4, 2r > g+1, 120 degrees, BP=AB=BD.")


if __name__ == "__main__":
    main()
