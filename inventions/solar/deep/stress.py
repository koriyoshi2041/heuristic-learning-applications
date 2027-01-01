"""Frozen 32-layer designs. Re-evaluate against a re-optimized Fig. 8 with common manufacturing errors."""

from search import *


def go():
    n = 32
    methods = {
        r["design"]: np.array(json.loads(r["thickness_nm"]))
        for r in csv.DictReader(open("fig8.csv"))
        if r["layers"] == "32" and r["design"] in ("polished", "normal", "balanced")
    }
    methods["combined"] = np.array(json.load(open("combined32.json"))["x"])
    names = list(methods)
    assert names[0] == "polished"
    gen = np.random.default_rng(170192)
    out = []
    batches = 256
    for k in ("independent", "common"):
        for j in range(batches):
            perturb = gen.uniform(-2, 2, n if k == "independent" else 1) * np.ones(n)
            theta = gen.uniform(0, 60)
            x = np.array(list(methods.values())) + perturb
            assert x.min() > 30 and x.max() < 250
            for label, a in [("normal", 0), ("45deg", 45), ("random", theta)]:
                scores = 1 - np.mean([Film(n, 601, a, pol)(x) for pol in (0, 1)], axis=0)
                out.append([k, j, label, a, *scores, *perturb])
        for label in ["normal", "45deg", "random"]:
            vals = np.array([o[4:8] for o in out if o[0] == k and o[2] == label])
            print(k, label, names, vals.mean(0) * 100, (vals > vals[:, 0:1]).sum(0))
    with open("stress.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "error",
                "id",
                "test",
                "angle_deg",
                *names,
                *["offset_nm_%d" % i for i in range(1, n + 1)],
            ]
        )
        w.writerows(out)


if __name__ == "__main__":
    go()
