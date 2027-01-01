"""Search sparse, approximately constant expressions. Uses ONLY q1, q2, v1, v2 as features."""

from pathlib import Path
from itertools import combinations, islice
import zipfile
import numpy as np
import json

D = Path(__file__).resolve().parent


def traces(kind="real_double_pend_h_1"):
    with zipfile.ZipFile(D / "invar_datasets.zip") as f:
        a = np.loadtxt(f.open(kind + ".txt"), comments="%")
    return [a[a[:, 0] == i, :6] for i in np.unique(a[:, 0])]


def parts(kind="real_double_pend_h_1"):
    runs = traces(kind)
    return [a[: int(0.55 * len(a))] for a in runs], [
        a[int(np.ceil(0.60 * len(a))) :] for a in runs
    ]


def basis(q, r, u, v):
    # Fourier basis for angles, velocities up to second order and even under time reversal.
    trig = {}
    for key, b in [
        ("a", q),
        ("b", r),
        ("a+b", q + r),
        ("a-b", q - r),
        ("2a", 2 * q),
        ("2b", 2 * r),
    ]:
        for fun in (np.cos, np.sin):
            trig[fun.__name__ + "(" + key + ")"] = fun(b)
    kinetic = {"u²": u**2, "v²": v**2, "uv": u * v}
    return {
        **kinetic,
        **trig,
        **{k + "*" + l: t * f for k, t in kinetic.items() for l, f in trig.items()},
    }


def series(a):
    table = basis(*a[:, 2:6].T)
    return list(table), np.column_stack(list(table.values()))


def changes(a, window=(0.08, 0.36)):
    names, A = series(a)
    t = a[:, 1]
    i, j = np.nonzero((t[:, None] - t >= window[0]) & (t[:, None] - t <= window[1]))
    E = A[i] - A[j]
    return names, E


def gram(blocks, weight="equal"):
    gs = []
    for a in blocks:
        keys, x = changes(a)
        G = x.T @ x / len(x)
        if weight == "equal":
            G /= G[0, 0]
        gs.append(G)
    return keys, np.mean(gs, axis=0)


def search(blocks, n=4, mode="all", weight="equal"):
    keys, G = gram(blocks, weight)
    inds = [
        i
        for i, k in enumerate(keys)
        if i > 0
        and (
            mode == "all"
            or (mode == "sum" and "*" not in k)
            or (
                mode == "own"
                and (
                    k == "v²"
                    or k
                    in [
                        "sin(a)",
                        "sin(b)",
                        "cos(a)",
                        "cos(b)",
                        "sin(2a)",
                        "sin(2b)",
                        "cos(2a)",
                        "cos(2b)",
                    ]
                )
            )
        )
    ]
    candidates = combinations(inds, n)
    best = np.inf
    while True:
        idx = np.asarray(list(islice(candidates, 10000)))
        if not len(idx):
            break
        M = G[idx[:, :, None], idx[:, None, :]]
        b = G[idx, 0]
        coeff = np.linalg.solve(M + np.eye(n) * 1e-12, -b[..., None])[..., 0]
        cost = G[0, 0] + (b * coeff).sum(axis=1)
        i = cost.argmin()
        if cost[i] < best:
            best = cost[i]
            terms = {
                keys[0]: 1.0,
                **{keys[j]: float(c) for j, c in zip(idx[i], coeff[i])},
            }
    return terms


def evaluate(a, f):
    names, x = changes(a)
    err = sum(x[:, names.index(k)] * v for k, v in f.items())
    return float(np.sqrt(np.mean(err**2) / np.mean(x[:, 0] ** 2)))


def models(tr):
    return {
        "own": search(tr, 3, "own"),
        "separate": search(tr, 4, "sum"),
        "small": search(tr, 3),
        "full": search(tr),
        "large": search(tr, 4, weight="raw"),
        "from0": search(tr[:1]),
        "from1": search(tr[1:]),
    }


if __name__ == "__main__":
    tr, te = parts()
    for k, f in models(tr).items():
        print(
            k,
            {l: round(x, 5) for l, x in f.items()},
            [round(evaluate(a, f), 5) for a in tr],
        )
