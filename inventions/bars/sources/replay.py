"""Arc length sampling and alignment for 40 mm pen strokes."""

import csv, json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from circles import solve

ROOT = Path(__file__).resolve().parent
N = 2000


def sample(x, closed):
    assert np.isfinite(x).all()
    if closed:
        x = np.vstack([x, x[0]])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(x, axis=0), axis=1))]
    u = np.linspace(0.0, s[-1], N, endpoint=not closed)
    return np.interp(u, s, x[:, 0]) + 1j * np.interp(u, s, x[:, 1])


def rms(x):
    return np.sqrt(np.mean(abs(x) ** 2))


def aligned(t, y, closed):
    t, y = t - t.mean(), y - y.mean()
    y *= rms(t) / rms(y)
    choices = []
    for z in (y, y[::-1]):
        if closed:
            c = np.fft.ifft(np.fft.fft(t) * np.conj(np.fft.fft(z)))
            z = np.roll(z, abs(c).argmax())
        r = np.vdot(z, t)
        choices.append(z * (r / abs(r)))
    return t, min(choices, key=lambda z: rms(z - t))


def metrics(t, y):
    def tree(z):
        return cKDTree(np.column_stack([z.real, z.imag]))

    a, b = tree(t), tree(y)
    f, g = a.query(b.data)[0], b.query(a.data)[0]
    return dict(
        CD_mm=f.mean() + g.mean(), ordered_RMS_mm=rms(t - y), Hausdorff_mm=max(f.max(), g.max())
    )
