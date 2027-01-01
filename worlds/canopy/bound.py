"""Independent spatial ray/segment test for the fixed, periodic shadow canopy.
Only Python 3 and NumPy required. Does not write files.
"""

import numpy as np

a = np.pi / 12
S, C = np.sin(a), np.cos(a)
D = 4 / 3
c = D * S
B = 0.5 - c
d = B / C
s = (np.sqrt(5.0) - 1) / 4.0


def f(x):
    return x / (1.0 + x)


def bound(L):
    # Supporting-line upper bound. Equality requires realizability of the
    # optimizer, checked below for L near 1/2.
    return (1 - L - B) * f(4) + (L - d) * (f(4 * s) - s * f(4))


def path(length, angle, center):
    angle = np.deg2rad(angle)
    steps = np.column_stack([np.cos(angle), np.sin(angle)]) * np.array(length)[:, None]
    pts = np.vstack([[0.0, 0.0], np.cumsum(steps, axis=0)])
    return pts - pts[center]


def three(L=0.5):
    return path([L - d, d, 1.0 - L], [-33.0, -90.0, 75.0], 2)


base = three()


# Use each full 2D segment from the current leaf plus four upstream and two
# downstream plants. Cover the entire target projection even for moving joints.
def ray_score(leaf, n, neighbors=base):
    pieces = [leaf] + [neighbors + np.array([k * D, 0]) for k in [-4, -3, -2, -1, 1, 2]]
    start = np.vstack([t[:-1] for t in pieces])
    delta = np.vstack([np.diff(t, axis=0) for t in pieces])
    L = np.linalg.norm(delta, axis=1)
    ray = np.array([-C, S])

    def cross(u, v):
        return u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]

    den = cross(delta, ray)
    keep = np.abs(den) > 1.0e-12
    score = 0.0
    for i in range(len(leaf) - 1):
        if not keep[i]:
            continue
        pt = start[i] + delta[i] * ((np.arange(n) + 0.5) / n)[:, None]
        # Intersection pt + t*ray = start + u*delta, with t>0 and u in [0,1].
        ids = keep.copy()
        ids[i] = False
        visible = np.ones(n, dtype=bool)
        for o, v, g in zip(start[ids], delta[ids], den[ids]):
            dr = pt - o
            u = cross(dr, ray) / g
            t = cross(dr, v) / g
            visible &= ~((u >= -1.0e-12) & (u <= 1 + 1.0e-12) & (t > 1.0e-12))
        score += L[i] * f(4 * abs(den[i]) / L[i]) * visible.mean()
    return score


if __name__ == "__main__":
    assert base[:, 0].max() - D < -1 and base[:, 0].min() + D > 1
    p = base @ np.array([S, C])
    assert np.isclose(p.min(), 0.0) and np.isclose(p.max(), 0.5)
    print("B, d, s:", B, d, s)
    for L in [0.50, 0.49, 0.45, 0.40]:
        direct = ray_score(three(L), 50000)
        print(
            "L %.2f   bound %.8f   rays %.8f   gain %+.4f%%"
            % (L, bound(L), direct, 100 * (direct / bound(0.5) - 1))
        )
        assert abs(direct - bound(L)) < 1e-5
    all_right = path([1.0], [75.0], 0)
    assert abs(ray_score(all_right, 50000) - (1 - B) * f(4)) < 1e-5
    assert abs(ray_score(all_right, 50000, all_right) - c * f(4)) < 1e-5
    # Arbitrary folds with nonuniform lengths, including overturned tips.
    rng = np.random.default_rng(787)
    excess = -np.inf
    count = 0
    for k in [1, 2, 4, 8, 16]:
        for _ in range(50):
            lengths = np.r_[rng.dirichlet(np.ones(k)), rng.dirichlet(np.ones(k))] / 2
            angles = rng.uniform(-90.0, 90.0, 2 * k)
            leaf = path(lengths, angles, k)
            excess = max(excess, ray_score(leaf, 256) - bound(0.5))
            count += 1
    assert excess < 1e-4
    print("random profiles:", count, "largest sampled gain minus bound:", excess)
