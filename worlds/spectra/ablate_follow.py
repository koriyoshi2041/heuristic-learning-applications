"""Paired interventions on the choice only, with the same four-band exclusion criterion."""

from after700 import *
from collections import Counter
import follow as f


def run():
    t, v = cases(False)
    n = len(t)
    post = list(csv.DictReader((D / "after700.csv").open()))
    ix0 = np.array([int(r["row_follow_csv_1based_including_header"]) - 82 for r in post])
    assert len(set(ix0)) == 4436
    keep = np.zeros(n, dtype=bool)
    keep[ix0] = True
    done = np.full(n, True)
    done[ix0] = [r["done_after700"] == "1" for r in post]
    z = np.ones((n, len(last)), dtype=bool)
    z[ix0] = np.array([[int(r[str(j)]) for j in last] for r in post])
    gen = np.array([str(N[i]).split(".")[2] for i, j, r in t])
    rocks = np.array([j for i, j, r in t])
    ids = np.arange(n)
    pred = {}
    foldparams = {}
    for key, func in [("first_two", simple), ("three", seen)]:
        f.features = func
        p = np.full(n, -1)
        for x in sorted(set(gen)):
            test = gen == x
            tr = (~test) & ~np.isin(rocks, rocks[test]) & ~done
            base, (hits, name, cut, lo, hi) = f.learn(v[tr], z[tr])
            p[test] = np.where(func(v)[name][test] < cut, lo, hi)
            if key == "three":
                foldparams[x] = (name, cut, lo, hi)
        pred[key] = p
        print(key, "score", z[ids, p][keep].sum(), "actions", Counter(last[i] for i in p[keep]))
    assert all(last[pred["three"][ix0[j]]] == int(r["cross"]) for j, r in enumerate(post))
    u = z[ids, pred["three"]].astype(int)
    b = z[:, last.index(730)].astype(int)
    q = z[ids, pred["first_two"]].astype(int)
    rng = np.random.default_rng(1723)
    for label, delta in [("fixed", u - b), ("first_two", u - q)]:
        groups = sorted(set(gen))
        g = np.array([(delta[gen == x].sum(), sum((gen == x) & keep)) for x in groups])
        s = g[rng.integers(0, len(groups), size=(10000, len(groups)))].sum(1)
        print(
            "against",
            label,
            "gains/losses",
            sum(delta == 1),
            sum(delta == -1),
            "group percentile points",
            100 * np.quantile(s[:, 0] / s[:, 1], [0.025, 0.5, 0.975]),
        )
    with (D / "decision.csv").open("w") as h:
        out = csv.writer(h)
        out.writerow(
            [
                "veg",
                "rock",
                "coverage",
                "R670",
                "R700",
                "R850",
                "feature",
                "threshold",
                "choice_first2",
                "choice_first3",
                "fixed730",
                "outcome_first2",
                "outcome_first3",
            ]
        )
        for k in ix0:
            i, j, frac = t[k]
            name, cut, _, _ = foldparams[gen[k]]
            out.writerow(
                [
                    N[i],
                    N[j],
                    frac,
                    *v[k, ix([670, 700, 850])],
                    name,
                    cut,
                    last[pred["first_two"][k]],
                    last[pred["three"][k]],
                    b[k],
                    q[k],
                    u[k],
                ]
            )
    # Only perturb readings used to pick a band. The score still evaluates the original scenes.
    with (D / "policy_noise.csv").open("w") as h:
        out = csv.writer(h)
        out.writerow(["uniform_half_width", "mean_excluded", "lo", "hi", "always730"])
        for eps in [0.0, 0.001, 0.002, 0.005, 0.01, 0.02]:
            x, y, t0 = v[:, ix([670, 700, 850])].T
            Nsim = 300
            counts = np.zeros(Nsim)
            for g in sorted(foldparams):
                sel = keep & (gen == g)
                name, cut, lo, hi = foldparams[g]
                dx, dy, dt = rng.uniform(-eps, eps, size=(3, Nsim, sel.sum()))
                a = x[sel] + dx
                m = y[sel] + dy
                e = t0[sel] + dt
                assert name in ("chord", "first_rise")
                var = m - a - ((e - a) / 6 if name == "chord" else 0)
                counts += np.where(var < cut, z[sel, lo], z[sel, hi]).sum(1)
            out.writerow(
                [eps, counts.mean(), *np.quantile(counts, [0.025, 0.975]), int(sum(b[keep]))]
            )
            print(eps, counts.mean(), np.quantile(counts, [0.025, 0.975]))


if __name__ == "__main__":
    run()
