"""Challenge the coarse spectra using other grain sizes or the paired instrument."""

from omission import *

w = A[select("UV", "EV")]


def run():
    with (D / "grain.csv").open("w") as h:
        out = csv.writer(h)
        out.writerow(
            [
                "instrument",
                "library",
                "added_nm",
                "geology_only",
                "with_plants",
                "minimum_plant_at_005",
            ]
        )
        for i, t in enumerate(V):
            same = EXT.copy()
            same[np.flatnonzero(test)[i]] = False
            for label, mask in [
                ("no TS-10A", K),
                ("fine + medium", EXT & ~test),
                ("other coarse + fine + medium", same),
            ]:
                q = A[mask]
                r = np.vstack([q, w])
                for p in [
                    (),
                    (450, 480),
                    (450, 480, 770),
                    (450, 480, 780),
                    (450, 480, 790),
                    (450, 480, 810, 920, 970),
                ]:
                    b = B + p
                    a = mimic(q, t, b)[0]
                    c = mimic(r, t, b)[0]
                    if c < 0.005:
                        u = r[:, ix(b)].T
                        z = t[ix(b)]
                        low = lp(
                            np.r_[np.zeros(len(q)), np.ones(len(w))],
                            np.r_[u, -u],
                            np.r_[z, -z] + 0.005,
                            [np.ones(len(r))],
                            [1.0],
                        ).fun
                    else:
                        low = ""
                    out.writerow(
                        [("Beckman", "Perkin")[i], label, "+".join(map(str, p)), a, c, low]
                    )


if __name__ == "__main__":
    run()
