"""Compare two separate tasks. Retain the published score at normal incidence
on the 300-point grid while maximizing an oblique average. Extra white-box budget."""

from challenge import *


def solve(n):
    f0 = Film(n, 300)
    fs = [Film(n, 300, t, p) for t in [20, 40, 60] for p in [0, 1]]
    base = match(n)
    target = f0(base) - 0.0003
    normal = np.array(json.load(open("best%d.json" % n))["x"])

    def grad(x):
        tup = [s.fg(x) for s in fs]
        return 1000 * np.mean([c for c, g in tup]), 1000 * np.mean([g for c, g in tup], axis=0)

    cons = dict(
        type="ineq", fun=lambda x: 1000 * (target - f0(x)), jac=lambda x: -1000 * f0.fg(x)[1]
    )
    starts = [normal * scale for scale in [1, 0.98, 0.96, 0.94, 0.92, 0.9, 0.88, 0.85]]
    starts.extend([seed(n, u) for u in [175.0, 183.0, 190.0, 195.0, 210.0]])
    picks = []
    for k, u in enumerate(starts):
        ans = minimize(
            grad,
            u,
            jac=True,
            method="SLSQP",
            bounds=[(30.0, 250.0)] * n,
            constraints=[cons],
            options={"ftol": 1e-8, "maxiter": 130},
        )
        val = f0(ans.x)
        print(n, k, ans.nfev, round(val, 6), round(ans.fun / 1000, 6))
        if val <= target + 1e-9:
            picks.append((ans.fun, k, ans.x))
    _, k, cfg = min(picks, key=lambda p: p[0])
    print("chosen", n, k, "vs", grad(base)[0] / 1000)
    assert abs((1 - original(cfg)[0]) - target) < 1e-7
    Path("balance%d.json" % n).write_text(
        json.dumps(
            dict(
                start=k,
                target=target,
                x=cfg.tolist(),
                cost=float(f0(cfg)),
                train_mean=grad(cfg)[0] / 1000,
            ),
            indent=2,
        )
        + "\n"
    )
    return dict(HSBO=base, normal=normal, balanced=cfg)


if __name__ == "__main__":
    rows = []
    paired = []
    for n in [20, 32]:
        candidates = solve(n)
        for theta in range(61):
            films = [Film(n, 1801, theta, p) for p in [0, 1]]
            for key, x in candidates.items():
                e = 1 - np.mean([f(x) for f in films])
                rows.append([n, theta, key, e])
        for k in candidates:
            arr = [e for m, t, j, e in rows if m == n and k == j and t % 20 != 0]
            print(n, k, np.mean(arr), min(arr))
        noise = np.random.default_rng(626 + n).uniform(-2, 2, (128, n))
        for theta in [0, 15, 35, 55]:
            films = [Film(n, 601, theta, p) for p in [0, 1]]
            for key, x in candidates.items():
                for i, d in enumerate(noise):
                    paired.append([n, theta, key, i, 1 - np.mean([s(x + d) for s in films])])
    for fname, headers, data in [
        ("balanced_angles", "layers deg design absorption", rows),
        ("balanced_error", "layers deg design sample absorption", paired),
    ]:
        with open(fname + ".csv", "w") as f:
            w = csv.writer(f)
            w.writerow(headers.split())
            w.writerows(data)
