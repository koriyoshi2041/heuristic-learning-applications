from search import *


def main():
    rows = []
    for n in (20, 32):
        f0 = Film(n, 300)
        fs = [Film(n, 300, t, p) for t in [20, 40, 60] for p in [0, 1]]
        ans0 = np.array(json.load(open("balance%d.json" % n))["x"])
        p = next(
            x
            for x in csv.DictReader(open("fig8.csv"))
            if int(x["layers"]) == n and x["design"] == "polished"
        )
        target = float(p["cost"]) - 0.0001

        def grad(x):
            vals = [s.fg(x) for s in fs]
            return 1000 * np.mean([c for c, g in vals]), 1000 * np.mean(
                [g for c, g in vals], axis=0
            )

        cons = dict(
            type="ineq", fun=lambda x: 1000 * (target - f0(x)), jac=lambda x: -1000 * f0.fg(x)[1]
        )
        ans = minimize(
            grad,
            ans0,
            jac=True,
            method="SLSQP",
            bounds=[(30.0, 250.0)] * n,
            constraints=[cons],
            options={"ftol": 1e-8, "maxiter": 200},
        )
        score = 1 - original(ans.x)[0]
        print(n, target, score, ans.success)
        if not ans.success:
            continue
        assert score <= target + 1e-9
        Path("combined%d.json" % n).write_text(
            json.dumps(
                dict(
                    target=target,
                    x=ans.x.tolist(),
                    cost=float(f0(ans.x)),
                    train_mean=grad(ans.x)[0] / 1000,
                ),
                indent=2,
            )
            + "\n"
        )
        fig8 = np.array(json.loads(p["thickness_nm"]))
        for key, cfg in [("polished", fig8), ("combined", ans.x)]:
            vals = []
            for theta in range(61):
                e = 1 - np.mean([Film(n, 1801, theta, pol)(cfg) for pol in [0, 1]])
                rows.append([n, theta, key, e])
                if theta % 20:
                    vals.append(e)
            print(key, np.mean(vals), min(vals), rows[-16])
    with open("combined_angles.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(["layers", "deg", "design", "absorption"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
