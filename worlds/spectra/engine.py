"""Adversarial areal mixtures and a certificate valid against every mixture."""

from pathlib import Path
import numpy as np
from scipy.optimize import linprog

D = Path(__file__).resolve().parent
import csv, gzip

with gzip.open(D / "bands.csv.gz", "rt", encoding="utf-8") as f:
    rows = csv.reader(f)
    X = np.array(next(rows)[1:], dtype=int)
    data = list(rows)
N = np.array([r[0] for r in data])
A = np.array([r[1:] for r in data], dtype=float)
del data


def select(*groups):
    return np.isin(np.array([s[:2] for s in N]), groups)


def get(name):
    return A[next(i for i, s in enumerate(N) if s.startswith(name))]


MAPLE = get("UV|Maple_")
FRESH = get("US|Basalt_fresh")
DEV = select("UM")
EXT = select("UM", "EM", "ER")
RED = (670, 850)


def ix(b):
    return np.searchsorted(X, b)


def valid(b):
    return [int(i) for i in X if min(abs(i - j) for j in b) >= 20]


def lp(c, *args):
    r = linprog(
        c,
        *args,
        method="highs-ds",
        options={"dual_feasibility_tolerance": 1e-9, "primal_feasibility_tolerance": 1e-9},
    )
    if not r.success:
        raise RuntimeError(r.message)
    return r


def fit(m, v, b, eps=0.005):
    # one LP variable for each mineral on either world and the plant fraction
    d = m[:, ix(b)].T
    a = np.c_[d, -d, -v[ix(b)]]
    n = m.shape[0]
    z = np.zeros(2 * n + 1)
    z[-1] = -1.0
    r = lp(
        z,
        np.r_[a, -a],
        np.full(len(b) * 2, eps),
        [np.r_[np.ones(n), np.zeros(n + 1)], np.r_[np.zeros(n), np.ones(n + 1)]],
        [1, 1],
    )
    left = r.x[:n]
    right = r.x[n:-1]
    f = r.x[-1]
    assert abs(left.sum() - 1) < 2e-7 and abs(right.sum() + f - 1) < 2e-7
    assert np.abs(a @ r.x).max() < eps + 2e-7
    return f, left, right


def score(m, v, b, eps=0.005, certificate=False):
    # In dual, choose a signed linear index w. min(Mw)>=lo, max(Mw)<=hi, v.w-lo=1.
    d = m[:, ix(b)]
    k = len(b)
    B = np.c_[d, -d]
    C = np.zeros((len(m) * 2, k * 2 + 2))
    C[: len(m), :-2] = B
    C[: len(m), -1] = -1
    C[len(m) :, :-2] = -B
    C[len(m) :, -2] = 1
    q = v[ix(b)]
    cost = np.r_[np.full(2 * k, eps), -1, 1]
    r = lp(
        cost,
        C,
        np.zeros(len(C)),
        [np.r_[q, -q, -1, 0]],
        [1],
        [(0, None)] * (2 * k) + [(None, None)] * 2,
    )
    w = r.x[:k] - r.x[k : 2 * k]
    return (r.fun, w) if certificate else r.fun


def hardest(m, v, b, eps=0.005):
    f, l, r = fit(m, v, b, eps)
    residual = np.abs((l - r) @ m - f * v)
    return max(valid(b), key=lambda j: residual[ix(j)])
