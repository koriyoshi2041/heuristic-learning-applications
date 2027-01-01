"""Unit squares, displacement positive right and down. Columns of nodes contiguous."""

import numpy as np
from scipy.linalg import cholesky_banded, cho_solve_banded
from scipy.sparse import coo_matrix


def unit(nu=0.3):
    D = np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) * 0.5]]) / (1 - nu**2)
    ax = np.array([-1, 1, 1, -1])
    ay = np.array([-1, -1, 1, 1])
    K = np.zeros((8, 8))
    for r in [-1, 1]:
        for s in [-1, 1]:
            gx = ax * (1 + ay * s / np.sqrt(3)) / 2
            gy = ay * (1 + ax * r / np.sqrt(3)) / 2
            B = np.zeros((3, 8))
            B[0, ::2] = B[2, 1::2] = gx
            B[1, 1::2] = B[2, ::2] = gy
            K += B.T @ D @ B / 4
    return K


class Beam:
    def __init__(self, w, h, half=False):
        self.w, self.h = w, h
        n = self.n = (w + 1) * (h + 1) * 2
        el = np.arange(n // 2).reshape(w + 1, h + 1).T
        self.dof = dof = (
            2 * np.stack([el[:-1, :-1], el[:-1, 1:], el[1:, 1:], el[1:, :-1]], 2)[:, :, :, None]
            + np.arange(2)
        ).reshape(-1, 8)
        self.K = unit()
        self.fixed = np.r_[2 * el[:, 0], n - 1] if half else np.array([2 * h, 2 * h + 1, n - 1])
        active = np.ones(n, bool)
        active[self.fixed] = False
        i, j = np.tril_indices(8)
        a, b = dof[:, i], dof[:, j]
        self.width = 2 * (h + 1) + 4
        self.idx = (abs(a - b) * n + np.minimum(a, b)).ravel()
        self.values = active[a] * active[b] * self.K[i, j]
        self.alltop = 2 * el[0] + 1

    def factor(self, E):
        A = np.bincount(
            self.idx,
            weights=(self.values * E.ravel()[:, None]).ravel(),
            minlength=self.width * self.n,
        ).reshape(self.width, self.n)
        A[0, A[0] == 0] = 1
        A[0, self.fixed] = 1
        self.L = cholesky_banded(A, lower=True, check_finite=False)

    def load(self, x):
        rhs = np.zeros((self.n, len(x)), order="F")
        rhs[self.alltop[x], np.arange(len(x))] = 1
        return cho_solve_banded((self.L, True), rhs, overwrite_b=True, check_finite=False).T

    def energies(self, u):
        v = u[:, self.dof].reshape(-1, 8)
        return ((v @ self.K) * v).sum(axis=1).reshape(len(u), -1)

    def c(self, x, u):
        return u[np.arange(len(x)), self.alltop[x]]


def spatial(w, h, r):
    m = np.arange(w * h).reshape(h, w)
    ii = []
    jj = []
    vv = []
    n = int(np.ceil(r)) - 1
    for y in range(-n, n + 1):
        for x in range(-n, n + 1):
            v = r - np.hypot(x, y)
            if v <= 0:
                continue
            sl = (slice(max(0, y), h + min(0, y)), slice(max(0, x), w + min(0, x)))
            i = m[sl].ravel()
            ii.extend(i)
            jj.extend(i - x - w * y)
            vv.extend(np.full(len(i), v))
    return coo_matrix((vv, (ii, jj)), shape=(w * h, w * h)).tocsr()


def oc(x, grad, vol, amount, move=0.2, dtustop=False):
    hi = 1e9
    lo = 0
    a = np.maximum(x - move, 0)
    b = np.minimum(x + move, 1)
    q = x * np.sqrt(np.maximum(0, -grad / vol))
    for _ in range(80):
        lm = (hi + lo) / 2
        new = np.clip(q / np.sqrt(lm), a, b)
        if new @ vol > amount:
            lo = lm
        else:
            hi = lm
        if (hi - lo) < (hi + lo) * (0.001 if dtustop else 1e-9):
            break
    return new
