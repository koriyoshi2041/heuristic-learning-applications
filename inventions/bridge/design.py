"""Constant-area half-mask, full FEM. SIMP then project to a binary grid."""

from fem import Beam, spatial, oc, np
from scipy.ndimage import label
import csv

W, H, B = 144, 24, 1382
L = W // 2


def expand(x):
    z = x.reshape(H, L)
    return np.hstack([z, z[:, ::-1]])


def fold(x):
    return x.reshape(-1, H, W)[:, :, :L] + x.reshape(-1, H, W)[:, :, L:][:, :, ::-1]


fixed = np.zeros((H, L), bool)
fixed[0, :] = 1
fixed[-2:, :2] = 1
free = ~fixed


def metrics(m):
    z = m.astype(int)
    q = z[:-1, :-1] + z[1:, 1:] - z[:-1, 1:] - z[1:, :-1]
    return label(z)[1], np.sum(abs(q) == 2)


def save(name, m):
    assert m.sum() == B and np.all(m[:, :L][fixed]) and (m == m[:, ::-1]).all()
    np.savetxt("layouts/" + name + ".csv", m, fmt="%d", delimiter=",")


def read(name):
    return np.loadtxt("layouts/" + name + ".csv", delimiter=",").astype(bool)


def display(m):
    for row in m[:, :L]:
        print("".join("#" if el else " " for el in row))


def scan(b, m, xx=np.arange(73)):
    b.factor(np.where(m, 1, 1e-9))
    u = b.load(xx)
    return b.c(xx, u), u


def start(name, steps=150, r=1.65, filename=None, step=4, post=False):
    fixed = globals()["fixed"].copy()
    if post:
        fixed[:, 0] = True
    free = ~fixed
    filename = filename or name
    b = Beam(W, H)
    xx = np.arange(0, L + 1, step) if name != "center" else np.array([L])
    multiplicity = np.where(xx == L, 1, 2)
    space = spatial(W, H, r)
    # mirror the filter at the mid-span, truncate at the outside edges
    A = (space.multiply(1.0 / (space @ np.ones(W * H))[:, None])).tocsr()
    rows = np.arange(W * H).reshape(H, W)[:, :L].ravel()
    cols = np.arange(W * H).reshape(H, W)[:, L:][:, ::-1].ravel()
    A = A[rows][:, rows] + A[rows][:, cols]
    A = A[free.ravel()][:, free.ravel()]
    A = A.multiply(1.0 / (A @ np.ones(free.sum()))[:, None]).tocsr()
    z = np.ones((H, L))
    budget = B / 2 - fixed.sum()
    x = np.full(free.sum(), budget / free.sum())
    hist = []
    for i in range(steps):
        beta = 0 if i < 60 else min(8, 2 ** ((i - 60) // 23))
        rho = A @ x
        if beta:
            q = np.tanh(beta * (rho - 0.5))
            T = 2 * np.tanh(beta / 2)
            z[free] = 0.5 + q / T
            der = beta * (1 - q * q) / T
        else:
            z[free] = rho
            der = np.ones_like(rho)
        b.factor(1e-9 + (1 - 1e-9) * expand(z) ** 3)
        u = b.load(xx)
        C = b.c(xx, u)
        power = 1 if name in ("mean", "center") else min(24, 2 + 2 * (i // 10))
        weights = multiplicity * (C / C.max()) ** (power - 1)
        weights = weights / weights.sum()
        g = fold(weights @ b.energies(u))[0][free]
        grad = A.T @ (-3 * z[free] ** 2 * (1 - 1e-9) * der * g)
        vol = A.T @ der
        hist.append([i + 1, power, beta, z.sum() * 2, C.max(), C[-1], xx[np.argmax(C)]])
        if i + 1 == steps:
            break
        move = 0.2 if i < 40 else 0.08 if i < 85 else 0.035 if i < 120 else 0.015
        proposal = oc(x, grad, vol, budget - z[free].sum() + vol @ x, move)
        x = np.maximum(1e-5, proposal)
    with open("layouts/" + filename + "_log.csv", "w") as f:
        w = csv.writer(f)
        w.writerow("iteration power beta area maximum center x_peak".split())
        w.writerows(hist)
    np.savetxt("layouts/" + filename + "_rho.csv", z, fmt="%.12g", delimiter=",")
    m = fixed.copy()
    m[free] = np.argsort(np.argsort(-z[free])) < budget
    return expand(m)


if __name__ == "__main__":
    import sys

    for nm in sys.argv[1:] or ["center", "mean", "power"]:
        m = start(nm)
        display(m)
        save(nm + "_raw", m)
        c, _ = scan(Beam(W, H), m)
        print(nm, metrics(m), c.max(), c[-1], c.argmax(), c[::4].round(1))
