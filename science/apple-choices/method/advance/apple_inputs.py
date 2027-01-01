"""Construct prospective, permutation-equivariant predictors from publicly visible trial variables."""

import numpy as np

X = np.load("full.npy", mmap_mode="r")
N = np.loadtxt("../apple/counts.csv", delimiter=",", dtype=int)[:, 3]
discard = (
    np.loadtxt("../apple/duplicates.csv", delimiter=",", dtype=int, skiprows=1)[:, 0]
    - 1
)
test = np.setdiff1d(np.arange(150, len(X)), discard)


def phase(x):
    return np.where(x[..., 2] > 0, 2, (x[..., 1] > 1).astype(int))


def inputs(x):
    a = x.transpose(1, 0, 2)
    n, s, last, mx, nfree = np.split(a[:, :, 5:-1].astype("f"), 5, axis=-1)
    t = a[:, :, 2]
    remain = a[:, :, 1]
    prev = a[:, :, 3, None] == np.arange(3)
    y = a[:, :, -1, None] == np.arange(3)
    known = n > 0
    avg = np.divide(s, n, where=known, out=np.full(n.shape, 5.5))
    val = (s + 1.1) / (n + 0.2)
    best = avg == np.where(known, avg, -1).max(-1, keepdims=True)
    top = val == val.max(-1, keepdims=True)
    gap = val - val.max(-1, keepdims=True)
    other = np.maximum(np.roll(val, 1, 2), np.roll(val, -1, 2))
    flash = ~known
    vs = (val * prev).sum(-1, keepdims=True)
    diff = np.clip(last - avg, -2, 2) * known
    regret = prev * (other - last).clip(0, 2)
    streak = np.zeros_like(n)
    for k in range(1, len(a)):
        streak[k] = (1 + streak[k - 1]) * prev[k]
    streak0 = streak.sum(2, keepdims=True)
    st = t[:, :, None]
    own = [
        n * 0.3,
        nfree * 0.4,
        known,
        best,
        prev,
        gap.clip(-3) / 2,
        (val - other).clip(-3, 3) / 2,
        (val - 5.5) * 0.5,
        (mx - 5.5) * known * 0.5,
        diff * 0.5,
        n == 1,
        n == 3,
        streak * 0.4,
        regret * 0.5,
        nfree == 0,
        (val - vs).clip(-3, 3) * 0.5 * (st > 0),
        prev * (nfree == st),
        prev * (last - 5.5) * 0.4,
        (last - 5.5) * known * 0.5,
        top,
        (n - nfree) == 3,
        (n - nfree) == 0,
        (nfree > 0) & (~prev),
    ]
    cols = [
        t * 0.2,
        remain * 0.2,
        (t + remain) == 1,
        a[:, :, 4] * 0.25,
        flash.any(2),
        best.sum(2) > 1,
        (val.max(2) - 5.5) * 0.5,
        (val.max(2) - val.min(2)) * 0.4,
        (best & prev).any(2),
        (nfree > 0).sum(2) * 0.5,
        (streak0[..., 0] == t),
        np.log1p(a[:, :, 0].astype("f")) * 0.25,
    ]
    ctx = phase(a)
    # Three independent behavioral contexts. Compute errors before updating on this response.
    baseline = (
        gap.clip(-2) * 1.6
        + flash * np.select([ctx == 0, ctx == 1], [0.25, 1.0], default=-0.5)[:, :, None]
        + prev * 1.8
    )
    logits = np.exp(baseline)
    q = 0.94 * logits / logits.sum(-1, keepdims=True) + 0.02
    h = np.stack(
        [
            flash,
            best,
            prev,
            (val - 5.5) * 0.45,
            np.sqrt(n) * 0.7,
            np.log(q) * 0.4,
            n == 1,
            n == 3,
            nfree > 0,
            (mx - 5.5).clip(-2, 2) * 0.4 * known,
            regret * 0.7,
            diff * 0.5,
            gap < -0.7,
            streak * 0.36,
            prev * (remain[:, :, None] <= 2),
        ],
        axis=-1,
    ).astype("f")
    # Remember residuals on several time scales; each update uses the corresponding current forecast.
    b = np.zeros((x.shape[0], 3, 3, h.shape[-1]), "f")
    eta = np.array([0.025, 0.12, 0.45], "f")[None, :, None]
    rows = np.arange(x.shape[0])
    mem = []
    corr = []
    for k in range(len(a)):
        w = b[rows, ctx[k]]
        z = np.einsum("nmd,nad->nam", w, h[k])
        z -= z.max(1, keepdims=True)
        p = q[k, :, :, None] * np.exp(z)
        p /= p.sum(1, keepdims=True)
        mem.append(np.concatenate([w[:, 1], b[:, :, 0].reshape(len(rows), -1)], axis=1))
        corr.append(np.concatenate([p, z.clip(-6, 0) * 0.3], axis=2))
        b[rows, ctx[k]] += eta * np.einsum("nam,nad->nmd", y[k, :, :, None] - p, h[k])
    arm = np.stack(own, axis=-1).astype("f")
    public = np.stack(cols, axis=-1).astype("f")
    return [
        z.swapaxes(0, 1).copy().astype("f")
        for z in (arm, public, np.stack(mem), np.stack(corr))
    ]


if __name__ == "__main__":
    a = inputs(X[:150, :800])
    for i, z in enumerate(a):
        np.save("a%d.npy" % i, z)
    print([z.shape for z in a])
