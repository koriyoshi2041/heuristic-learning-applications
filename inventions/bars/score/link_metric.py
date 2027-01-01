"""NumPy implementation of the LInK scoring protocol with FFT-based pruning."""

from pathlib import Path
import os, sys

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"
import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / "sources"
sys.path.insert(0, str(SRC))
from circles import solve

N = 2000
TAU = 2 * np.pi
ORDER = "ABCDEFGHIJKLMNOQPRSTUVWXYZ"


def vec(p):
    p = np.asarray(p, dtype=np.float64)
    return p[..., 0] + 1j * p[..., 1]


def scale(x):
    return np.sqrt(np.mean(abs(x - x.mean()) ** 2))


def uniform(x, n=N):
    # OptimJax.py 48-67 repeats the first point and stops 10^-6 before the end.
    lengths = np.r_[0, np.cumsum(abs(np.diff(x)))]
    if lengths[-1] <= 0:
        raise ValueError("A nonzero segment is required")
    return np.r_[x[0], np.interp(np.linspace(-1e-6, 1 - 1e-6, n)[1:], lengths / lengths[-1], x)]


def preprocess(x):
    x = uniform(x, 200)
    x = (x - x.mean()) / scale(x)
    return x * np.exp(-1j * np.angle(x[abs(x).argmax()]))


def chamfer(x, t):
    trees = [cKDTree(np.c_[z.real, z.imag]) for z in (x, t)]
    a, b = trees
    return a.query(b.data, workers=1)[0].mean() + b.query(a.data, workers=1)[0].mean()


def search(x, t, angles):
    """Return MSE and angle after the code's minimum-sum-of-lengths shift.
    The rotation grid is unchanged. For each rotation and direction, the least
    MSE over *all* shifts bounds the MSE at the selected L1 shift from below.
    This saves a 100 x 2000 x 2000 distance tensor. No coarse registration.
    """
    n = len(t)
    assert len(x) == n
    ft = np.fft.fft(t).conj()
    energy = np.mean(abs(x) ** 2 + abs(t) ** 2)
    corr = np.array([np.fft.ifft(np.fft.fft(z) * ft) for z in (x, x[::-1])]) / n
    # corr[j] = mean(conj(t[i]) * x[i+j]); signs and traversal as OptimJax.
    phase = np.exp(1j * np.array(angles))
    mse = energy - 2 * (phase[:, None, None] * corr[None, :, :]).real
    order = np.argsort(mse.min(2).ravel(), kind="stable")
    radius = abs(x).max() + abs(t).max()
    best = np.inf
    for pair in order:
        idx, rev = divmod(pair, 2)
        lower = mse[idx, rev]
        seed = lower.argmin()
        if lower[seed] > best + 2e-13 * energy:
            break
        z = (x[::-1] if rev else x) * phase[idx]
        views = np.lib.stride_tricks.sliding_window_view(np.r_[z, z[:-1]], n)
        l1 = abs(views[seed] - t).mean()
        # |d_i|^2 <= radius*|d_i|. At the true L1 minimizer,
        # E|d|^2 <= radius times the L1 cost of any feasible shift.
        viable = np.flatnonzero(lower <= radius * l1 + 2e-13 * energy)
        if not rev:
            viable = (-np.sort((-viable) % n)) % n
        costs = np.empty(len(viable))
        for j in range(0, len(viable), 64):
            costs[j : j + 64] = abs(views[viable[j : j + 64]] - t).mean(1)
        win = viable[costs.argmin()]
        loss = np.mean(abs(views[win] - t) ** 2)
        if loss < best or (loss == best and idx < best_idx):
            best, best_idx = loss, idx
    return best, float(angles[best_idx])


def ordered(x, t):
    return search(x, t, [0.0])[0]


def align(x, t):
    tr = x.mean()
    sc = scale(x)
    _, rot = search((x - tr) / sc, t, np.linspace(0, TAU, 100))
    return tr, sc, rot


def apply(t, tr, sc, rot):
    return tr + sc * t * np.exp(-1j * rot)


def close(x):
    center = (x[0] + x[-1]) / 2
    a = np.angle(x[-1] - center)
    b = np.angle(x[0] - center)
    arcs = [center + abs(x[0] - center) * np.exp(1j * np.linspace(s, b, 200)) for s in (a, a + TAU)]
    y = arcs[0] if abs(arcs[0] - x.mean()).sum() > abs(arcs[1] - x.mean()).sum() else arcs[1]
    return np.r_[x, y]


def prepare(raw):
    x = vec(raw)
    partial = abs(x[0] - x[-1]) > 1.1 * abs(x[0] - x[1])
    full = close(x) if partial else x
    t = uniform(preprocess(full))
    cut = N
    if partial:
        rt = apply(t, *align(uniform(full), t))
        cut = abs(rt - x[-1]).argmin()
    return t, int(cut), scale(x)


def trim(y, target):
    lo, hi = sorted(abs(y - p).argmin() for p in (target[0], target[-1]))
    if lo == hi:
        raise ValueError("The target endpoints map to the same mechanism point.")
    left = uniform(y[lo : hi + 1])
    right = uniform(np.r_[y[hi:], y[: lo + 1]])
    if ordered(left, target) <= ordered(right, target):
        return uniform(left), lo, hi
    return uniform(right), hi, lo


def full_solution(z, l):
    a, x, b = [np.array(z[l + "_" + suffix], float) for suffix in ("A", "x0", "node_types")]
    assert 3 <= len(a) <= 20 and (a.sum(1) > 0).all() and np.array_equal(a, a.T)
    q = solve(a[None], x[None], b.reshape(1, -1, 1), np.linspace(0, TAU, N))[0]
    if not np.isfinite(q).all():
        raise ValueError(l + ": full cycle invalid")
    return vec(q[-1])


def measure(y, target, sc, og):
    path = uniform(y)
    return chamfer(path / sc, target / sc) * og, TAU * ordered(path / sc, target / sc) * og**2


def score(y, task):
    t, cut, og = task
    full = uniform(y)
    tr, sc, rot = align(full, t)
    target = apply(t if cut == N else uniform(t[:cut]), tr, sc, rot)
    path = full if cut == N else trim(full, target)[0]
    cd = chamfer(path / sc, target / sc) * og
    od = TAU * ordered(path / sc, target / sc) * og**2
    return cd, od, target, sc, rot
