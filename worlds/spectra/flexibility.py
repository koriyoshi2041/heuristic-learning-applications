"""Do extra bands still rule out every fit if many other plant spectra are available?"""

from omission import *


def run():
    w = A[select("UV", "EV")]
    r = np.vstack([m, w])
    print("plant references", len(w))
    with (D / "ts10a_flex.csv").open("w") as h:
        out = csv.writer(h)
        out.writerow(["library", "extras", "Beckman", "Perkin"])
        for label, M0 in [("geology", m), ("maple", y), ("all", r), ("restored", A[EXT])]:
            for p in [
                (),
                (450,),
                (480,),
                (450, 480),
                (450, 480, 780),
                (450, 480, 810, 920),
                (450, 480, 810, 920, 970),
            ]:
                errors = [mimic(M0, t, B + p)[0] for t in V]
                out.writerow([label, "+".join(map(str, p)), *errors])
    with (D / "ts10a_min_fraction.csv").open("w") as h:
        out = csv.writer(h)
        out.writerow(["sample", "tolerance", "minimum_plant_fraction"])
        for sample, t in zip(N[test], V):
            u = r[:, ix(B)].T
            z = t[ix(B)]
            for e in [0.0, 0.005]:
                fit = lp(
                    np.r_[np.zeros(len(m)), np.ones(len(w))],
                    np.r_[u, -u],
                    np.r_[z, -z] + e,
                    [np.ones(len(r))],
                    [1.0],
                )
                print("lower bound all", e, fit.fun, flush=True)
                out.writerow([sample, e, fit.fun])
    data = list(csv.DictReader((D / "ts10a.csv").open()))
    if len(data) < 100:
        return
    # Richer library contains the maple-only library. Only pairs that already failed on maple can fail again.
    ok = [
        x
        for x in data
        if min(float(x[k]) for k in ("Beckman_error", "Perkin_error")) > 0.005 + 1e-8
    ]
    result = []
    for x in ok:
        extra = tuple(int(x["extra_" + i + "_nm"]) for i in ("1", "2"))
        errs = [mimic(r, t, B + extra)[0] for t in V]
        result.append([*extra, *errs])
    with (D / "ts10a_pairs_flex.csv").open("w") as h:
        out = csv.writer(h)
        out.writerow(["nm1", "nm2", "Beckman", "Perkin"])
        out.writerows(result)
    print("pairs", len(ok), "survived", sum(min(row[2:]) > 0.005 + 1e-8 for row in result))


if __name__ == "__main__":
    run()
