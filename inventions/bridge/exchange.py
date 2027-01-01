"""Swap full cells on an already cut bridge.
Recover exact one-cell energy changes with block elimination and local inverses.
The two moves interact, so score proposals by a second solve before accepting.
"""

from snap import *
from fem import unit
from functools import lru_cache
import time, sys

D = 2 * (H + 1)
K = unit()
ii = np.arange(H)[:, None] * 2 + np.array([0, 1, D, D + 1, D + 2, D + 3, 2, 3])


# Keep only edge candidates. Exclude deletions and additions making checkerboards.
def neighbors(m):
    p = np.pad(m, ((1, 1), (1, 0)))
    p = np.column_stack((p, p[:, -1]))
    shifts = [
        p[1 + dy : 1 + dy + H, 1 + dx : 1 + dx + L] for dy, dx in [(0, 1), (1, 0), (0, -1), (-1, 0)]
    ]
    a = ~fixed.copy()
    bad = np.zeros_like(m)
    for i, (dy, dx) in enumerate([(1, 1), (1, -1), (-1, -1), (-1, 1)]):
        opposite = p[1 + dy : 1 + dy + H, 1 + dx : 1 + dx + L]
        bad |= (opposite != m) & (shifts[i] == m) & (shifts[i - 3] == m)
    # Edge checkerboards across the symmetry line or exterior are impossible.
    a &= (np.stack(shifts) != m).any(axis=0)
    ids = np.argwhere(a & ~bad)
    return ids


def assemble(m):
    M = np.zeros((L + 1, D, D))
    U = np.zeros((L, D, D))
    for j in range(H):
        z = ii[j]
        p, q = np.ix_(z, z)
        for r, s in zip(*np.triu_indices(8)):
            a, b = z[r], z[s]
            if b < a:
                a, b = b, a
            v = K[r, s] * m[j]
            if a < D <= b:
                U[:, a, b - D] += v
            else:
                t = a // D
                M[t : t + L, a % D, b % D] += v
                if a != b:
                    M[t : t + L, b % D, a % D] += v
    return M, U


# Centred symmetric (pin in y) or antisymmetric (remove translation at left foot).
def condense(m, ids, base, odd, local):
    A, B = (v.copy() for v in base)
    fixed = np.zeros((L + 1, D), bool)
    fixed[-1, int(odd) :: 2] = 1
    fixed[0, -1] = 1
    if odd:
        fixed[0, -2] = 1
    fixed |= A.diagonal(axis1=1, axis2=2) == 0
    A[fixed] = 0
    A.transpose(0, 2, 1)[fixed] = 0
    A[fixed.nonzero() + (fixed.nonzero()[1],)] = 1
    B[fixed[:-1]] = 0
    B.transpose(0, 2, 1)[fixed[1:]] = 0
    f = np.zeros((L + 1, D, L + 1))
    f[np.arange(L + 1), 1, np.arange(L + 1)] = ~fixed[:, 1]
    P = np.empty_like(B)
    for k in range(L + 1):
        A[k] = np.linalg.inv(A[k])
        if k < L:
            P[k] = -A[k] @ B[k]
            f[k + 1] += P[k].T @ f[k]
            A[k + 1] += B[k].T @ P[k]
    # Right-to-left: recover the diagonal and first off-diagonal of K^-1.
    for k in range(L, -1, -1):
        f[k] = A[k] @ f[k]
        if k < L:
            f[k] += P[k] @ f[k + 1]
            if local:
                B[k] = P[k] @ A[k + 1]
                A[k] += B[k] @ P[k].T
    c = f[:, 1, :].diagonal()
    if not local:
        return c
    y, x = ids.T
    p = ii[y]
    ix = x[:, None] + p // D
    iy = p % D
    x1, x2 = ix[:, :, None], ix[:, None, :]
    y1, y2 = iy[:, :, None], iy[:, None, :]
    G = np.where(
        x1 == x2,
        A[x1, y1, y2],
        np.where(x1 < x2, B[x[:, None, None], y1, y2], B[x[:, None, None], y2, y1]),
    )
    V = f[ix, iy]
    # Count elements at each corner excluding the changing element itself.
    p = np.pad(m.astype(int), ((1, 1), (1, 1)))
    count = p[:-1, :-1] + p[:-1, 1:] + p[1:, :-1] + p[1:, 1:]
    cnt = count[y[:, None] + [0, 0, 1, 1], x[:, None] + [0, 1, 1, 0]] - m[y, x, None]
    # centreline has extra kinematic constraints, accounted for in condensed()
    constraint = np.zeros_like(V[:, :, 0], bool)
    constraint |= (ix == L) & (iy % 2 == int(odd))
    constraint |= (ix == 0) & (iy == D - 1)
    if odd:
        constraint |= (ix == 0) & (iy == D - 2)
    gone = (np.repeat(cnt, 2, axis=1) == 0) & ~constraint
    key = gone @ 2 ** np.arange(8)
    mats = np.stack([condensed(int(i)) for i in key])
    # Fixed DOFs have artificial 1s on G's diagonal. Set their response to zero.
    G[constraint] = 0
    sign = np.where(m[y, x], -1.0, 1.0)[:, None, None]
    T = sign * mats
    M = np.linalg.solve(np.eye(8) + T @ G, T)
    change = -np.einsum("ijk,ijk->ik", V, M @ V)
    return c, change


@lru_cache(None)
def condensed(bits):
    indices = np.flatnonzero((bits >> np.arange(8)) & 1)
    if not len(indices):
        return K
    t = K - K[:, indices] @ np.linalg.solve(K[np.ix_(indices, indices)], K[indices])
    t[:, indices] = 0
    t[indices, :] = 0
    return t


def evaluate(m, ids=None):
    base = assemble(m)
    a, b = [condense(m, ids, base, odd, ids is not None) for odd in [False, True]]
    if ids is None:
        return 0.5 * (a + b)
    return 0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1])


def test(nm):
    a = read(nm)
    m = a[:, :L].copy()
    c, _ = scan(Beam(W, H), a)
    ids = neighbors(m)
    t = time.perf_counter()
    C, d = evaluate(m, ids)
    print(
        "check",
        nm,
        len(d),
        "time",
        round(time.perf_counter() - t, 3),
        "max C",
        max(C),
        "diff soft void",
        abs(C - c).max(),
    )
    for j in np.linspace(0, len(ids) - 1, 19).astype(int):
        test = m.copy()
        test[tuple(ids[j])] ^= True
        if metrics(expand(test)) != (1, 0):
            continue
        pred = C + d[j]
        actual = evaluate(test)
        if not np.allclose(actual, pred, rtol=1e-6):
            print(ids[j], d[j].min(), d[j].max(), max(abs(actual - pred)))
    print("check +", d[~m[tuple(ids.T)]].min(), "check -", d[m[tuple(ids.T)]].min())


if __name__ == "__main__" and sys.argv[1:2] == ["test"]:
    test("mean")
    test("power")
    test("power_post")
