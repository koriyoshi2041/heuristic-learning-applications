"""Photovoltaic stack simulator. Objective returns 1 - photocurrent fraction."""

import os, sys, warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for key in ("VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "work" / "mpl"))
import numpy as np

if not hasattr(np, "trapz"):
    np.trapz = np.trapezoid
import PyMoosh as pm
from PyMoosh.photo import photo, solar
from functools import lru_cache


def original(x, n=300, theta=0, pol=0, eps=(2.0, 3.0)):
    x = list(x)
    assert len(x) % 2 == 0
    s = pm.Structure(
        [1.0, *eps, "SiA"],
        [0] + [1, 2] * (len(x) // 2) + [3],
        np.array([0.0] + x + [30000.0]),
        verbose=False,
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", np.exceptions.ComplexWarning)
        return photo(s, theta, pol, 375, 750, len(x) + 1, n)


@lru_cache(None)
def data(n):
    s = pm.Structure(
        [1.0, 2.0, 3.0, "SiA"], [0, 1, 2, 3], np.array([0.0, 30.0, 30.0, 30000.0]), verbose=False
    )
    wl = np.linspace(375.0, 750.0, n)
    eps = np.array([s.polarizability(w)[0][-1] for w in wl])
    w = np.asarray(solar(wl)).copy()
    w[[0, -1]] *= 0.5
    return wl, eps, w / w.sum()


class Film:
    """Call f(x) for scalar or batched costs, f.fg(x) for scalar cost plus analytic gradient."""

    def __init__(self, layers=10, n=300, theta=0, pol=0, eps=(2.0, 3.0), ambient=1.0):
        assert layers % 2 == 0
        wl, si, w = data(n)
        H = np.array([ambient**2] + list(eps) * (layers // 2), complex)
        E = np.vstack((np.broadcast_to(H[:, None], (layers + 1, n)), si))
        z = np.sqrt(E - (ambient * np.sin(np.radians(theta))) ** 2)
        adm = z if pol == 0 else z / E
        self.r = (adm[:-1] - adm[1:]) / (adm[:-1] + adm[1:])
        self.phi = 4j * np.pi * z[1:-1] / wl
        self.tau = -np.expm1(-4 * np.pi * z[-1].imag * 30000 / wl)
        self.w = w
        self.wl = wl
        self.layers = layers

    def spectrum(self, x):
        p = self.r[-1]
        for j in range(self.layers - 1, -1, -1):
            h = p * np.exp(self.phi[j] * np.asarray(x)[..., j, None])
            p = (self.r[j] + h) / (1 + self.r[j] * h)
        return self.tau * (1 - abs(p) ** 2)

    def __call__(self, x):
        return 1 - self.spectrum(x) @ self.w

    def fg(self, x):
        p = self.r[-1]
        phases = np.exp(self.phi * np.asarray(x)[:, None])
        local = []
        for j in range(self.layers - 1, -1, -1):
            r = self.r[j]
            h = p * phases[j]
            den = 1 + r * h
            factor = (1 - r * r) / (den * den)
            local.append((self.phi[j] * h * factor, phases[j] * factor))
            p = (r + h) / den
        u = 2 * np.conj(p) * self.w * self.tau
        grad = np.empty(self.layers)
        for j, (dx, dp) in enumerate(reversed(local)):
            grad[j] = np.dot(u, dx).real
            u = u * dp
        return 1 - self.w @ (self.tau * (1 - abs(p) ** 2)), grad


if __name__ == "__main__":
    for t, p in ((0, 0), (25, 1), (60, 0)):
        f = Film(10, 300, t, p)
        x = np.arange(10) * 15.0 + 41
        a = original(x, 300, t, p)
        print(f(x), 1 - a[0], np.max(abs(f.spectrum(x) - a[-1])))
        assert abs(f(x) - (1 - a[0])) < 1e-12
        E = np.eye(10) * 1e-4
        numeric = (f(x + E) - f(x - E)) / 2e-4
        assert np.max(abs(f.fg(x)[1] - numeric)) < 1e-9
