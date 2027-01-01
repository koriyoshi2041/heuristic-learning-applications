"""Optimize a periodic spline of main-axis torque. Integrate once to obtain stored energy."""

from assist import *
from scipy.sparse import eye, hstack, vstack
from scipy.integrate import cumulative_trapezoid


def solve(w=0.5, jitter=0.38, margin=0.14, Dmax=128, jerk=15200):
    # Compact, periodic cubic B-splines representing torque in N m.
    n = round(T / w)
    th = np.arange(n * 10) * w / 10
    rows = np.arange(len(th))
    i = rows // 10
    u = rows / 10 - i
    B = sp.csr_matrix(
        (
            np.r_[
                (1 - u) ** 3 / 6,
                (3 * u**3 - 6 * u * u + 4) / 6,
                (-3 * u**3 + 3 * u * u + 3 * u + 1) / 6,
                u**3 / 6,
            ],
            (np.tile(rows, 4), np.r_[i - 1, i, i + 1, i + 2] % n),
        ),
        shape=(len(rows), n),
    )
    D = sp.csr_matrix(
        (
            np.r_[np.ones(n), -np.ones(n)],
            (np.tile(np.arange(n), 2), np.r_[np.arange(n) + 1, np.arange(n)] % n),
        ),
        shape=(n, n),
    ) / (w * rad)
    # Minimize worst case and nominal maxima. Reduce recharge peak and total variation in slope.
    m, M = envelope(th, jitter)
    q = drag + np.maximum(load(th), load(th + 180))
    A = []
    b = []

    def limit(x, r, k=None):
        a = np.zeros((x.shape[0], 3))
        if k is not None:
            a[:, k] = -1
        A.append(hstack([x, a, sp.csr_matrix((x.shape[0], n))]))
        b.append(np.broadcast_to(r, x.shape[0]))

    # Margin for ±3% calibration. Both signs of torque are allowed.
    for fac in [0.97, 1.03]:
        limit(fac * B, -M, 0)
        limit(-fac * B, m - margin)
    limit(B, -q, 1)
    limit(eye(n), 0, 2)
    for f in [1.0, -1.0]:
        limit(f * D, Dmax)
        limit(f * (D @ D), jerk)
        A.append(hstack([f * D @ D, np.zeros((n, 3)), -eye(n)]))
        b.append(np.zeros(n))
    c = np.r_[np.zeros(n), 1.0, 0.74, 0.25, np.full(n, 0.00000055)]
    result = linprog(
        c,
        A_ub=vstack(A),
        b_ub=np.concatenate(b),
        A_eq=[np.r_[np.ones(n), np.zeros(n + 3)]],
        b_eq=[0.0],
        bounds=[(-4.8, 0.34)] * n + [(0, None)] * (3 + n),
        method="highs",
        options={"presolve": True},
    )
    if not result.success:
        raise RuntimeError(result.message)
    print(result.fun, result.x[n : n + 3])
    return result.x[:n]


def evals(c, t):
    n = len(c)
    w = T / n * rad
    s = BSpline((np.arange(n + 7) - 3) * w, c[np.arange(-1, n + 2) % n], 3)
    S = s.antiderivative()
    m = np.arange(18000) * 0.01 * rad
    return S(t * rad) - S(m).min() + 0.018, s(t * rad), s.derivative()(t * rad)


def main():
    c = solve()
    dump("controls.csv", "theta_deg torque_Nm", zip(np.arange(len(c)) * T / len(c), c))
    t = np.arange(18000) * 0.01
    U, M, D = evals(c, t)
    R, d, dd, pressure, curvature = geometry(U, M, D)
    dump(
        "design.csv",
        "theta_deg phi_deg R_mm dr_dphi d2r_dphi2 energy_J torque_Nm pressure_deg curvature_mm_inv",
        zip(t, 2 * t, R, d, dd, U, M, pressure, curvature),
    )
    print("R", R.min(), R.max(), "rho+", 1 / curvature.max(), "press", pressure.max())
    print(
        "M",
        M.min(),
        M.max(),
        "D",
        abs(D).max(),
        "return delta",
        evals(c, np.array([0.0, 180.0]))[0],
    )
    m, H = envelope(t)
    p = np.maximum(load(t), load(t + 180)) + drag
    print(
        "old",
        p.max(),
        H.max(),
        "new",
        (p + M).max(),
        (H + 0.97 * M).max(),
        "lowest",
        (m + 1.03 * M).min(),
    )


if __name__ == "__main__":
    main()
