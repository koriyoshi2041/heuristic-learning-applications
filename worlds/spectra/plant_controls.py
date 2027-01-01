"""Compare the explanation with vs without explicitly labelled flower spectra."""

from omission import *

w = select("UV", "EV")
flowers = np.array(["flower" in x.lower() for x in N])
with (D / "plant_controls.csv").open("w") as f:
    z = csv.writer(f)
    z.writerow(["library", "n_vegetation", "instrument", "bands", "best_error", "lower_at_005"])
    for label, c in [
        ("all", w),
        ("without_flower_labels", w & ~flowers),
        ("only_ECOSTRESS", select("EV")),
        ("only_maple", np.array([x.startswith("UV|Maple_") for x in N])),
    ]:
        r = np.vstack([m, A[c]])
        for instrument, t in zip(["Beckman", "Perkin"], V):
            for b in [B, B + (450, 480), B + (450, 480, 780)]:
                a = mimic(r, t, b)[0]
                val = ""
                if a <= 0.005:
                    u = r[:, ix(b)].T
                    v = t[ix(b)]
                    val = lp(
                        np.r_[np.zeros(len(m)), np.ones(c.sum())],
                        np.r_[u, -u],
                        np.r_[v, -v] + 0.005,
                        [np.ones(len(r))],
                        [1.0],
                    ).fun
                z.writerow([label, c.sum(), instrument, len(b), a, val])
