"""Two-rate, forgetting Q model. Equations 5–7 in Hattori et al., Cell (2019).
Likelihood is pooled over development animals, focused on the dry-port subset.
Fit in parallel across sessions. Right is +1. Bias expressed in logit units.
"""

from task import read
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def stack(split):
    items = list(read(split))
    n = max(len(a) for _, _, _, a, b in items)
    shape = (n, len(items))
    a = np.zeros(shape, dtype=int)
    b = a.copy()
    gap = a.copy()
    for i, (m, d, j, c, r) in enumerate(items):
        a[: len(c), i] = c
        b[: len(r), i] = r
        gap[1 : len(j), i] = np.diff(j) - 1
    mask = np.zeros_like(a, dtype=bool)
    mask[10:] = (b[9:-1] == 0) & (a[10:] != 0)
    return a, b, gap, mask


def logits(w, arrays):
    win, loss, forget, gain, bias = w
    a, b, gap, mask = arrays
    # q updated for both ports at each previous trial and decayed for missing trials.
    mult = np.where(b, 1 - win, 1 - loss)
    pause = (1 - forget) ** gap
    inc = win * b
    delta = np.zeros_like(a, dtype=float)
    left = right = np.zeros(a.shape[1])
    for i in range(len(a) - 1):
        positive = a[i] == 1
        right = (
            np.where(positive, right * mult[i] + inc[i], right * (1 - forget))
            * pause[i + 1]
        )
        left = (
            np.where(positive, left * (1 - forget), left * mult[i] + inc[i])
            * pause[i + 1]
        )
        delta[i + 1] = right - left
    return gain * delta + bias


def train():
    arrays = stack("dev")
    a, b, gap, mask = arrays

    def objective(w):
        return np.logaddexp(0, -a[mask] * logits(w, arrays)[mask]).mean()

    attempts = [
        minimize(
            objective,
            np.array(x, dtype=float),
            bounds=[(0, 1)] * 3 + [(0, 60), (-10, 10)],
            method="L-BFGS-B",
            options={"ftol": 1e-10},
        )
        for x in [[0.25, 0.25, 0.05, 3, 0], [0.5, 0.15, 0.2, 6, 0]]
    ]
    best = min(attempts, key=lambda s: s.fun)
    assert best.success
    return best.x


def run(w, split):
    arrays = stack(split)
    a, b, gap, mask = arrays
    scores = logits(w, arrays)
    return [u[m] for u, m in zip(scores.T, mask.T) if m.any()]


if __name__ == "__main__":
    w = train()
    print(w)
    np.savetxt("rl_dev.txt", w)
