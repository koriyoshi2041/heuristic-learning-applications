"""Evaluation uses frozen controls, additional angular samples and perturbed operation."""

from optimize import evals
from assist import *
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline
from scipy.optimize import linprog


def read():
    return np.loadtxt(root / "controls.csv", delimiter=",", skiprows=1)[:, 1]


def harmonic(t):
    # Mean-zero inversion of just the three recurring torque peaks. Half-turn periodic.
    q = np.array(
        [
            sum(W * 0.5 * (wave(t, a, b) + wave(t + 180, a, b)) for a, b in events if a % 180 in v)
            for v in [[2, 3], [74, 75], [110, 109]]
        ]
    )
    return (q.mean(1)[:, None] - q).T


def gains():
    t = np.arange(0, T, 0.025)
    m, H = envelope(t)
    P = harmonic(t)
    q = drag + np.maximum(load(t), load(t + 180))
    A = []
    b = []
    for g in [0.97, 1.03]:
        A.extend(
            [
                np.column_stack((-g * P, np.zeros((len(t), 2)))),
                np.column_stack((g * P, -np.ones(len(t)), np.zeros(len(t)))),
            ]
        )
        b.extend([m - 0.14, -H])
    A.append(np.column_stack((P, np.zeros(len(t)), -np.ones(len(t)))))
    b.append(-q)
    s = linprog(
        [0.0, 0.0, 0.0, 1.0, 0.74],
        A_ub=np.vstack(A),
        b_ub=np.concatenate(b),
        bounds=(0, None),
        method="highs",
    )
    assert s.success
    return s.x[:3]


def test():
    c = read()
    g = gains()
    q = np.arange(0, T, 0.0025)
    L, H = envelope(q)
    B = harmonic(q)
    U, V, D = evals(c, q)
    base = drag + load(np.r_[q, q + 180])
    assert np.allclose(evals(c, np.array([0.0, 180.0]))[0], U[0])
    print("gains", g)
    # For the auxiliary profile, gradients between adjacent spline coefficients bound |u'| and |u''|.
    bound = np.max(abs(np.roll(c, 1) + np.roll(c, -1) - 2 * c)) / (rad * T / len(c)) ** 2
    pathB = bound + np.pi**3 / 2 * 2 * W * 1.26 / (4 * rad) ** 3
    pad = (bound * 1.03 + np.pi**3 / 2 * 2 * W * 1.26 / (4 * rad) ** 3) * (0.0025 * rad) ** 2 / 8
    floor = 0.135
    point = H - 0.97 * (L - floor) / 1.03
    details = dict(
        floor=floor,
        uniform_step_deg=0.0025,
        gains=list(g),
        max_d2=bound,
        interp_pad=pad,
        lower_bound_peak=point.max(),
        lower_witness=q[point.argmax()],
        design_peak_bound=np.max(H + V + 0.03 * abs(V)) + pad,
        design_floor_bound=np.min(L + V - 0.03 * abs(V)) - pad,
    )
    assert details["design_floor_bound"] > floor
    print(details)
    (root / "bound.json").write_text(json.dumps(details, indent=2))
    curves = {"locks": 0 * V, "inverse": B.sum(1), "tuned": B @ g, "spline": V}
    vals = []
    for name, u in curves.items():
        v = base + np.tile(u, 2)
        vals.append(
            [
                name,
                max(v),
                min(v),
                np.mean(v),
                np.max(H + u + 0.03 * abs(u)),
                np.min(L + u - 0.03 * abs(u)),
                np.ptp(cumulative_trapezoid(u, q * rad)),
            ]
        )
    print(np.array(vals))
    dump(
        "comparison.csv",
        "variant nominal_peak_Nm nominal_min_Nm mean_Nm worst_Nm lowest_Nm stored_J",
        vals,
    )
    dump(
        "cycle.csv",
        "theta_deg nominal_Nm exact_inverse_Nm limited_inverse_Nm design_Nm",
        zip(np.r_[q, q + 180][::20], *[(base + np.tile(x, 2))[::20] for x in curves.values()]),
    )
    # independent-width, cam phase, spring errors, both follower inertia and a drive-friction term.
    return curves


def holdout(curves):
    rng = np.random.default_rng(280037)
    h = 0.04
    t = h * np.arange(round(360 / h))

    def grad(a):
        return (np.roll(a, -1) - np.roll(a, 1)) / (2 * h * rad)

    def build(x):
        v = np.tile(x[::16], 2)
        u = np.r_[0, cumulative_trapezoid(v, t * rad)]
        u += 0.018 - u.min()
        r, d, dd, *_ = geometry(u, v, grad(v))
        return r, d, dd

    mats = {k: build(x) for k, x in curves.items() if k != "locks"}
    rows = []
    edge = []
    for i in range(512):
        outer = i >= 256
        base = rng.uniform(0.69, 1.07)
        q = np.full_like(t, base)
        phi = rng.uniform(-0.35, 0.35) if not outer else rng.uniform(-0.78, 0.78)
        for a, b in events:
            q += (
                W
                * rng.uniform(0.77, 1.24)
                * wave(
                    t,
                    a,
                    b,
                    int(rng.integers(0, 6 if outer else 4)),
                    rng.uniform(-0.15, 0.15),
                    rng.uniform(0.89, 1.11),
                )
            )
        # Extra printer resistance during transfer. Amplitudes are bench assumptions.
        q += rng.uniform(0.05, 0.75) * np.sin(np.pi * np.clip((t - 187.2) / 64.8, 0, 1)) ** 2
        speed = rng.uniform(6, 10)
        m = rng.uniform(0.06, 0.22)
        fp = F0 * rng.uniform(0.97, 1.03)
        k = K * rng.uniform(0.92, 1.08)
        # dissipative mechanical losses always increase forward torque.
        fr = rng.uniform(0.01, 0.04)
        bearing = rng.uniform(0.005, 0.026)

        def shift(x):
            return np.interp((t - phi) % 360, np.r_[t, 360], np.r_[x, x[0]])

        out = {"locks": q}
        for tag, (r, d, dd) in mats.items():
            force = fp + k * (r - R0) + m * dd / 1000 * (4 * np.pi / speed) ** 2
            assert np.min(force) > 50.0
            M = 2 * force * d / 1000
            out[tag] = q + shift(M + fr * abs(M) + bearing)
        for name, v in out.items():
            rows.append(
                [
                    i,
                    int(outer),
                    speed,
                    phi,
                    fp,
                    k,
                    m,
                    fr,
                    bearing,
                    name,
                    v.max(),
                    v.min(),
                    1 - v.max() / q.max(),
                    v.mean(),
                ]
            )
    dump(
        "stress.csv",
        "case outer seconds offset_deg preload_N k_N_per_mm mass_kg loss offset_Nm variant peak_Nm minimum_Nm reduction mean_Nm",
        rows,
    )
    for outer in [0, 1]:
        for key in out:
            a = np.array([x[-4:] for x in rows if x[1] == outer and x[-5] == key])
            edge.append(
                [
                    outer,
                    key,
                    np.median(a[:, 0]),
                    np.quantile(a[:, 0], 0.95),
                    np.median(a[:, 2]),
                    a[:, 1].min(),
                    sum(a[:, 1] < 0),
                    sum(a[:, 2] > 0),
                    a[:, 3].mean(),
                ]
            )
    dump(
        "stress_summary.csv",
        "outer variant median_peak_Nm p95_peak_Nm median_gain lowest_Nm reverse_cases improved_cases mean_Nm",
        edge,
    )


if __name__ == "__main__":
    holdout(test())
