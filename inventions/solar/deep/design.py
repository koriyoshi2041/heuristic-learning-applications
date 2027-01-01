"""Normal-incidence multilayer benchmark, 300 wavelengths. One adjoint sweep per solve."""

import numpy as np
from pathlib import Path
import json, sys
from scipy.optimize import minimize


def reference(npts=300):
    name = Path("spectrum%d.csv" % npts)
    if not name.exists():
        import PyMoosh as pm
        from PyMoosh.photo import solar

        si = pm.Material("SiA", verbose=False)
        wl = np.linspace(375.0, 750.0, npts)
        index = np.sqrt([si.get_permittivity(t) for t in wl])
        photon = solar(wl)
        np.savetxt(
            name,
            np.stack([wl, index.real, index.imag, photon], axis=1),
            delimiter=",",
            header="nm,n,k,photon",
        )
    wl, n, k, w = np.loadtxt(name, delimiter=",", unpack=True)
    w[[0, -1]] *= 0.5
    return wl, n + 1j * k, w / w.sum()


def objective(n, pts=300):
    wl, substrate, w = reference(pts)
    ix = np.tile(np.sqrt([2.0, 3.0]), n // 2)
    i0 = np.r_[1, ix[:-1]]
    r = (i0 - ix) / (i0 + ix)
    base = (ix[-1] - substrate) / (ix[-1] + substrate)
    q = (4j * np.pi * ix[:, None]) / wl[None, :]
    absorb = w * (1 - np.exp(-4 * np.pi * substrate.imag * 30000 / wl))

    def f(x):
        phase = np.exp(x[:, None] * q)
        prev = base
        dd = np.empty_like(phase)
        g = np.empty_like(phase)
        for j in range(n - 1, -1, -1):
            y = prev * phase[j]
            z = 1 / (1 + r[j] * y)
            prev = (r[j] + y) * z
            slope = z * z * (1 - r[j] ** 2)
            g[j] = slope * y * q[j]
            dd[j] = slope * phase[j]
        grad = 2 * absorb * prev.conj()
        gv = np.empty(n)
        for j in range(n):
            gv[j] = np.sum((grad * g[j]).real)
            grad *= dd[j]
        return 1 - absorb @ (1 - abs(prev) ** 2), gv

    return f


def relax(cost, x, budget=300):
    res = minimize(
        cost,
        x,
        jac=True,
        method="L-BFGS-B",
        bounds=[(30.0, 250.0)] * len(x),
        options={"maxfun": budget, "maxiter": budget, "gtol": 1e-11, "ftol": 1e-14, "maxcor": 24},
    )
    return float(res.fun), res.x, res.nfev


if __name__ == "__main__":
    for n in [10, 20, 32]:
        f = objective(n)
        test = np.full(n, 100.0)
        print("100 nm", 1 - f(test)[0])
        assert (
            max(
                abs((f(test + d)[0] - f(test - d)[0]) / 0.002 - g)
                for d, g in zip(np.eye(n) * 0.001, f(test)[1])
            )
            < 1e-9
        )
        for thick in [30, 48, 80, 110, 170, 240]:
            c, x, k = relax(f, np.full(n, float(thick)))
            print(n, thick, "cost", round(c, 8), k, np.round(x, 1))
