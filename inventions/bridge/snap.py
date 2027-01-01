"""Consistent export: close zero-thickness corners, then balance the budget."""

from design import *
from scipy.ndimage import convolve


def corners(z):
    q = z.astype(int)
    return abs(q[1:, 1:] + q[:-1, :-1] - q[:-1, 1:] - q[1:, :-1]) == 2


def clean(z, rho):
    z = z.copy()
    # Resolve checkerboards by adding the higher-density pixel.
    while (v := corners(z)).any():
        i, j = np.argwhere(v)[0]
        view = np.s_[i : i + 2, j : j + 2]
        q = np.where(z[view], -1, rho[view]).argmax()
        z[i + q // 2, j + q % 2] = 1
    # Retain the main part. A disconnected speck has no load path.
    cc, n = label(z)
    z = cc == cc[0, 0]
    assert z[fixed].all()

    def trychange(remove):
        for idx in np.argsort((rho if remove else -rho).ravel()):
            if fixed.flat[idx] or z.flat[idx] != remove:
                continue
            z.flat[idx] = not remove
            if not corners(z).any() and label(z)[1] == 1 and z[:, -1].any():
                return
            z.flat[idx] = remove
        raise ValueError("no feasible cell")

    while z.sum() > B // 2:
        trychange(True)
    while z.sum() < B // 2:
        trychange(False)
    return expand(z)


def snap(nm):
    m = read(nm + "_raw")
    rho = np.loadtxt("layouts/" + nm + "_rho.csv", delimiter=",")
    a = clean(m[:, :L], rho)
    assert metrics(a) == (1, 0)
    save(nm, a)
    c, _ = scan(Beam(W, H), a)
    print(nm, np.sum(a != m) // 4, round(c.max(), 3), round(c[-1], 3), c.argmax(), c[::4].round(1))
    return a


if __name__ == "__main__":
    for nm in ["center", "mean", "power"]:
        snap(nm)
