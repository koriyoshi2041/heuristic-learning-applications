"""One fixed shape, normalized current speed 1, mean settling speed <= .24."""

from filters import tilted, score, np

nt, nphi = 901, 361
m = score(tilted(np.array([0.24]), np.ones(1)), 1.0, 5, [70.0], nt, nphi)[0]
delta = (np.pi / (2 * (nt - 1)) + np.pi / (5 * (nphi - 1))) / 2
print("grid worst, continuous lower, drift ceiling", m, m - delta, 0.24)
assert m - delta > 0.24
