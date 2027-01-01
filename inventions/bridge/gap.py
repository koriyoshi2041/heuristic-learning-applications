"""One load is enough for a lower bound on the maximum over all loads."""

from design import *


def check(a):
    # The left half of the mirrored scheme is reflected here so x=0 is midspan.
    v = np.loadtxt("witness.csv", delimiter=",").ravel()
    assert v.shape == (a.n,) and not v[a.fixed].any()
    energy = a.energies(v[None])[0].reshape(H, L)[:, ::-1]
    return 0.5 * (
        2 * v[1] - energy[fixed].sum() - np.sort(energy[free])[-(B // 2 - fixed.sum()) :].sum()
    )


def lower(iters=220):
    b = Beam(L, H, True)
    n = free.sum()
    amount = B // 2 - fixed.sum()
    rho = np.ones((H, L))
    rho[free] = amount / n
    record = []
    for i in range(iters):
        b.factor(rho[:, ::-1])
        u = b.load([0])
        e = b.energies(u)[0].reshape(H, L)[:, ::-1]
        bound = 0.5 * (2 * u[0, 1] - e[fixed].sum() - np.sort(e[free])[-amount:].sum())
        if i == 0 or bound > best:
            best = bound
            np.savetxt("witness.csv", u.reshape(L + 1, -1), fmt="%.16g", delimiter=",")
        record.append([i + 1, u[0, 1] / 2, bound, best])
        rho[free] = np.maximum(oc(rho[free], -e[free], np.ones(n), amount), 1e-5)
    np.savetxt(
        "lower.csv", record, header="iteration,center_trial,lower,best", comments="", delimiter=","
    )
    print("witness", check(b), best)


if __name__ == "__main__":
    lower()
