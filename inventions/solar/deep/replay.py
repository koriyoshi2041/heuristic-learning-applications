from search import *
from design import relax


def run():
    out = []
    for n in (10, 20, 32):
        data = list(csv.reader(open("../compare/summary.csv")))
        base = next(r for r in data if r[0] == str(n) and r[1].startswith("Bennet"))
        x = np.array(json.loads(base[-1]))
        best = np.array(
            json.load(open("best%d.json" % n))["x"]
            if n > 10
            else json.load(open("../design.json"))["thickness_nm"]
        )
        v, y, nfev = relax(Film(n).fg, x)
        print(n, "refine printed", v, "ours", Film(n)(best), "rounded", Film(n)(best.round()))
        designs = {"printed": x, "polished": y, "normal": best, "round_nm": best.round()}
        x2 = np.array(
            json.loads(
                next(
                    r
                    for r in csv.DictReader(open("../compare/fig8_vector_estimate.csv"))
                    if int(r["layers"]) == n
                )["thickness_nm_estimated"]
            )
        )
        designs["vector"] = x2
        designs["vector_fit"] = relax(Film(n).fg, x2)[1]
        if n > 10:
            designs["balanced"] = np.array(json.load(open("balance%d.json" % n))["x"])
        for k, a in designs.items():
            score = 1 - original(a)[0]
            assert abs(score - Film(n)(a)) < 1e-11
            z = [
                float(1 - (Film(n, 1801, t, 0)(a) + Film(n, 1801, t, 1)(a)) / 2) for t in range(61)
            ]
            held = np.mean([s for i, s in enumerate(z) if i % 20 != 0])
            print(k, "abs, tilt", 1 - score, held)
            out.append([n, k, score, z[0], held, json.dumps(a.tolist())])
    with open("fig8.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(
            ["layers", "design", "cost", "fraction1801", "non_training_angles", "thickness_nm"]
        )
        w.writerows(out)


if __name__ == "__main__":
    run()
