from search import *
from design import objective


def match(n):
    with open("../compare/summary.csv") as fp:
        row = min(
            (
                r
                for r in csv.DictReader(fp)
                if int(r["layers"]) == n and "HSBO" in r["algorithm"] and r["thickness_nm"]
            ),
            key=lambda r: float(r["min_cost"]),
        )
    x = np.array(json.loads(row["thickness_nm"]))
    assert abs(1 - original(x)[0] - float(row["min_cost"])) < 1.0e-12
    return x


def score():
    rows = []
    stress = []
    for n in (20, 32):
        x = np.array(json.load(open("best%d.json" % n))["x"])
        refs = {
            "HSBO": match(n),
            "uniform_100": np.full(n, 100.0),
            "core": seed(n, 200, False),
            "edges": seed(n, 200),
            "fitted": x,
            "round_nm": x.round(),
        }
        assert abs(objective(n)(x)[0] - Film(layers=n)(x)) < 1e-12
        rng = np.random.default_rng(2027010105 + n)
        sample = rng.uniform(-2.0, 2.0, (128, n))
        for name, cfg in refs.items():
            for theta, npts in [
                (0, 300),
                (0, 1801),
                (15, 1801),
                (30, 1801),
                (45, 1801),
                (60, 1801),
            ]:
                vals = [float(Film(n, npts, theta, p)(cfg)) for p in (0, 1)]
                rows.append([n, name, theta, npts, *vals, np.mean(vals)])
            if name in ("HSBO", "fitted", "round_nm"):
                print(name, n, np.round(np.array(rows[-6:], object)[:, -1].astype(float), 6))
                # Manufacturing errors perturb realized thicknesses, including those on design bounds.
                a = Film(n, 601)
                for j, config in enumerate(sample + cfg):
                    stress.append([n, name, j, float(a(config))])
        # Controlled black-box restarts using same 987/1749-ish cost scale. No analytical derivatives.
        print("unstructured start", n)
        for label, init in [
            ("uniform", np.full(n, 110.0)),
            ("periodic", seed(n, 200, False)),
            ("endcaps", seed(n, 200)),
            ("endcaps212", seed(n, 212)),
        ]:
            rec = Record(n)
            sol = rec.optimize(init, label)
            ab.append([n, label, sol.nfev, sol.fun])
            print(label, sol.nfev, sol.fun)
    for fn, h, vals in [
        ("ablation", "layers start calls cost", ab),
        ("direction", "layers method degree npts TE TM unpolarized", rows),
        ("noise", "layers method sample cost", stress),
    ]:
        with open(fn + ".csv", "w") as f:
            w = csv.writer(f)
            w.writerow(h.split())
            w.writerows(vals)
    for n in [20, 32]:
        a, b, c = [
            np.array([v for m, k, i, v in stress if m == n and k == name])
            for name in ["HSBO", "fitted", "round_nm"]
        ]
        print("±2nm", n, np.median(a), np.median(b), np.median(c), sum(b < a), sum(c < a))


if __name__ == "__main__":
    ab = []
    score()
