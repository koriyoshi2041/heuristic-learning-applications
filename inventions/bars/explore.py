import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "sources"))
from replay import solve, aligned, sample, metrics, rms

src = Path(__file__).resolve().parent / "sources"
data = dict(np.load(src / "reference.npz"))
targets = dict(zip(data["letters"], data["targets"]))


def read(l, D=data):
    return [D[l + "_" + k].astype(float) for k in ("A", "x0", "node_types", "angles")]


def target(l):
    v = targets[l]
    return (v - 0.5 * (v.max(0) + v.min(0))) * 40 / np.ptp(v, axis=0).max()


def run(l, D=data, n=3000, full=False):
    a, x, b, t = read(l, D)
    return solve(a[None], x[None], b[None], np.linspace(*(t if not full else [0, 2 * np.pi]), n))[0]


def check(l, D=data, n=2048):
    a, x, b, t = read(l, D)
    with np.errstate(invalid="ignore"):
        pos = run(l, D, n, True)
        out = []
        for i in range(3, len(a)):
            if b[i, 0]:
                continue
            j, k = np.flatnonzero(a[i, :i])
            u, v = pos[i] - pos[j], pos[i] - pos[k]
            margin = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) / (
                np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1)
            )
            out.append((np.nanmin(margin), i))
    return np.isnan(pos).any(), min(out)


if __name__ == "__main__":
    for l in targets:
        a, x, b, t = read(l)
        print(
            l,
            check(l),
            np.ptp(run(l)[-1], 0).max(),
            np.min([np.linalg.norm(x[j] - x[k]) for j, k in zip(*np.where(a))]),
        )
        if l in "KGNEB":
            print(np.round(target(l)[::10], 2).T)
