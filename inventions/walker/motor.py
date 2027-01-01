from slot import *
from scipy.optimize import least_squares


def angle(t, q):
    z = np.exp(1j * np.radians(t + q[0]))
    for i in range(1, len(q), 2):
        z = z + q[i] + 1j * q[i + 1]
        z = z / abs(z)
    return np.angle(z, deg=True)


def cal(q, z=original, t=np.linspace(290, 440, 91)):
    p = mechanism(z, angle(t, q))[0][-1]
    return p.real - np.linspace(p.real[0], p.real[-1], len(p)), p.imag


def test(p, formula=angle):
    theta = np.linspace(0, 360, 7201)
    e = angle(theta, p)
    q = mechanism(original, e)[0][-1]
    r, h = cal(p, t=np.linspace(290, 440, 1001))
    print(
        "param",
        p,
        "slip height",
        np.ptp(r),
        np.ptp(h),
        "range speed",
        np.min(np.diff(np.unwrap(np.radians(e)))) * 180 / np.pi * 20,
        np.max(np.diff(np.unwrap(np.radians(e)))) * 180 / np.pi * 20,
    )


def fit(n):
    def residual(p):
        e = angle(np.array([290, 440]), p) - [-70, 80]
        return np.r_[cal(p)[0], e * 500]

    np.random.seed(53)
    results = []
    for _ in range(5):
        p = np.r_[0, np.random.randn(n * 2) * 0.13]
        res = least_squares(
            residual, p, bounds=([-40] + [-0.46] * (n * 2), [40] + [0.46] * (n * 2)), max_nfev=125
        )
        results.append(res)
    p = min(results, key=lambda k: k.cost).x

    def f(z):
        r = cal(z[:-2], t=np.linspace(290, 440, 151))[0]
        return np.r_[z[-1] - r, r - z[-2]]

    e = lambda z: angle(np.array([290, 440]), z[:-2]) - [-70, 80]
    res = minimize(
        lambda z: z[-1] - z[-2],
        np.r_[p, -1, 1],
        method="SLSQP",
        constraints=[dict(type="eq", fun=e), dict(type="ineq", fun=f)],
        bounds=[(-45, 45)] + [(-0.48, 0.48)] * (n * 2) + [(-4, 0), (0, 4)],
        options={"maxiter": 80, "ftol": 2e-11},
    )
    print(res.message, res.fun, e(res.x))
    p = res.x[:-2]
    test(p)
    return p


if __name__ == "__main__":
    out = {}
    for n in (1, 2, 3):
        out[str(n)] = fit(n).tolist()
        (here / "motor.json").write_text(json.dumps(out, indent=2))
