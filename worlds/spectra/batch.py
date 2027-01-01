"""Parametric LP. Re-use the last optimal mixture basis only when still feasible."""

from engine import *
from scipy.spatial import ConvexHull


def many(m, plants, b, eps=0.005):
    d = m[:, ix(b)]
    v = plants[:, ix(b)]
    k = len(b)
    if k <= 4:
        d = d[ConvexHull(d).vertices]
    # scale both mixtures by 1/f, so cost T=sum x=1/f, sum y=T-1.
    # d.T(x-y)+z=v, z in [-eps*T,eps*T], z=a-b, a+b=eps*T.
    n = len(d)
    E = np.eye(k)
    z = np.zeros(2 * k)
    C = np.vstack(
        [
            np.c_[d.T, -d.T, E, -E],
            np.r_[np.ones(n), -np.ones(n), z],
            np.c_[-np.full((k, n), eps), np.zeros((k, n)), E, E],
        ]
    )
    rhs = np.column_stack([v, np.ones(len(v)), np.zeros_like(v)])
    c = np.r_[np.ones(n), np.zeros(n + 2 * k)]
    val = np.full(len(v), np.nan)
    attempted = 0
    while np.isnan(val).any():
        ii = np.flatnonzero(np.isnan(val))
        i = ii[0]
        attempted += 1
        r = lp(c, None, None, C, rhs[i])
        active = r.x > 1e-9
        val[i] = 1 / r.fun
        if active.sum() != C.shape[0]:
            continue
        Z = C[:, active]
        inv = np.linalg.inv(Z)
        z = rhs[ii] @ inv.T
        good = (z.min(1) >= -1e-9) & (np.max(np.abs(z @ Z.T - rhs[ii]), axis=1) < 1e-8)
        y = c[active] @ inv
        assert (y @ C - c).max() < 1e-7
        val[ii[good]] = 1 / (z[good] @ c[active])
    return val, attempted


if __name__ == "__main__":
    import sys

    for b in [RED, (670, 850, 640, 750), (470, 550, 670, 850), (670, 710, 740, 850)]:
        m = A[EXT]
        v = A[select("EV")]
        s, n = many(m, v, b)
        print(b, n, np.quantile(s, [0, 0.1, 0.5, 0.9, 1]), flush=True)
        for i in [19, 258]:
            assert abs(s[i] - score(m, v[i], b)) < 1e-7
