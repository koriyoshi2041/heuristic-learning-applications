"""Compare a fixed-speed crank with slotted radial drive on the same frame."""

from walk import *
from scipy.optimize import minimize
from types import SimpleNamespace
from functools import lru_cache

STRIDE = planex(original)[4]


def load(n):
    return json.loads((here / (n + ".json")).read_text())


def drive(deg, beta, u, v):
    t = np.radians(deg + beta)
    return np.degrees(t + np.angle(1 + (u + 1j * v) * np.exp(-1j * t)))


def track(x, deg):
    return mechanism(x[:12], drive(deg, *x[12:]))


def seed(x, phase, u, v):
    return np.r_[x[2:], phase, 20 * u, 20 * v]


def unpack(q):
    return np.r_[original[:2], q[:11], q[11:13] / 20]


def analyze(x, n=25):
    # Vectorize across evaluations and input angles.
    u = np.linspace(0, 1, n + 1)
    t = np.r_[290 + u * 150, np.linspace(445, 645, 2 * n + 1)]
    p, c = track(x, t)
    y = p[-1, :, : n + 1]
    rise = y.imag
    slip = y.real - (y.real[:, 0, None] * (1 - u) + y.real[:, -1, None] * u)
    low = rise.min(1)
    lift = p[-1].imag.max(1) - low
    outside = p[-1, :, n + 1 :].imag.min(1)
    gap = np.vstack(
        [
            c.min(2) - 0.0235,
            original[2:].sum() - x[2:12, :, 0].sum(0),
            p.real.min((0, 2)) + 107.15,
            33.71 - p.imag.max((0, 2)),
            low + 91.89,
            -91.72 - low,
            lift - 22.36,
            -3.58 - p[-1].real.max(1),
            p[:-1].imag.min((0, 2)) + 77,
            outside - low - 1.035,
            0.43**2 - x[13, :, 0] ** 2 - x[14, :, 0] ** 2,
        ]
    ).T
    return slip, rise, gap, y.real[:, -1] - y.real[:, 0] - STRIDE


def solve(start, scope="slot", w=0.35, n=30, budget=170, first=False):
    def fun(Q):
        x = Q[:, :13].copy()
        x[:, 11:] /= 20
        x = np.c_[np.broadcast_to(original[:2], (len(Q), 2)), x].T[:, :, None]
        s, h, g, v = analyze(x, n)
        z = Q[:, 13:]
        return np.column_stack(
            [
                v,
                g,
                s - z[:, 0, None],
                z[:, 3, None] + z[:, 0, None] - s,
                h - z[:, 1, None],
                z[:, 2, None] + z[:, 1, None] - h,
            ]
        )

    @lru_cache(maxsize=2)
    def jac(t):
        x = np.array(t)
        a = fun(x + np.eye(len(x)) * 1.0e-6)
        return ((a - value(t)) / 1e-6).T.copy()

    @lru_cache(maxsize=3)
    def value(t):
        return fun(np.array(t)[None])[0]

    lb = np.r_[original[2:] * 0.67, -52.0, -8.55, -8.55, -7, -92, 0, 0]
    ub = np.r_[np.minimum(65.70, original[2:] * 1.38), 52, 8.55, 8.55, 4, -89, 0.968, 8]
    if scope == "plain":
        lb[11:13] = -1.0e-9
        ub[11:13] = 1.0e-9
    if scope == "only":
        lb[:10] = original[2:] - 1e-7
        ub[:10] = original[2:] + 1e-7
    z = np.clip(np.r_[start, -1.5, -91.84, 0.92, 3.0], lb, ub)

    def c(z):
        return value(tuple(z))

    def deriv(z):
        return jac(tuple(z))

    eq = lambda z: c(z)[:1]
    iq = lambda z: c(z)[1:]
    cs = [
        dict(type="eq", fun=eq, jac=lambda z: deriv(z)[:1]),
        dict(type="ineq", fun=iq, jac=lambda z: deriv(z)[1:]),
    ]
    res = minimize(
        lambda z: z[-1] + w * z[-2],
        z,
        jac=lambda z: np.r_[np.zeros(len(z) - 2), w, 1.0],
        method="SLSQP",
        bounds=list(zip(lb, ub)),
        constraints=cs,
        options={"maxiter": budget, "ftol": 5e-9},
    )
    x = unpack(res.x)
    s, h, g, v = analyze(x[:, None, None], 300)
    print(
        scope,
        w,
        res.nit,
        round(res.fun, 4),
        np.round([np.ptp(s), np.ptp(h), g.min(), v[0]], 6),
        np.round(x, 4),
        flush=True,
    )
    return res.x[:13], x


def save(x, name):
    (here / (name + ".json")).write_text(
        json.dumps(
            dict(x=x[:12].tolist(), beta=x[12], u=x[13], v=x[14], start=290, stride=float(STRIDE)),
            indent=2,
        )
    )


if __name__ == "__main__":
    st = seed(original, 0, 0, 0)
    simple, x = solve(st, "plain", 0.4)
    save(x, "plain")
    for i, init in enumerate([st, simple, seed(original, -3, -0.14, 0.12)]):
        a, x = solve(init)
        save(x, "slot" + str(i))
        b, x = solve(a, w=1.5, n=60)
        save(x, "flat" + str(i))
