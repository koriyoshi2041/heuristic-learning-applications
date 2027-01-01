"""Test the minimum vegetation fraction with a separate dual LP and write matching recipes."""

from omission import *

w = select("UV", "EV")


def run():
    certificates = []
    with (D / "tolerance.csv").open("w") as h:
        out = csv.writer(h)
        out.writerow(["detector", "bands", "tolerance", "minimum_vegetation"])
        for d, t in zip(["Beckman", "Perkin"], V):
            for b in [B, B + (450, 480), B + (450, 480, 780)]:
                r = np.vstack([m, A[w]])[:, ix(b)]
                name = np.r_[N[K], N[w]]
                cost = np.r_[np.zeros(len(m)), np.ones(len(A[w]))]
                nf = len(b)
                s = t[ix(b)]
                exact = mimic(np.vstack([m, A[w]]), t, b)[0]
                for e in [0.003, 0.004, 0.005, 0.0055, 0.006, 0.007, 0.008, 0.009, 0.010, 0.012]:
                    if e + 1e-9 < exact:
                        out.writerow([d, len(b), e, "infeasible"])
                        continue
                    # Maximize lower bound h+u.t-e*|u| where h+u.r_i <= cost_i.
                    dual = lp(
                        np.r_[-s + e, s + e, -1],
                        np.c_[r, -r, np.ones(len(r))],
                        cost,
                        None,
                        None,
                        [(0, None)] * (2 * nf) + [(None, None)],
                    )
                    cert = dual.x[:nf] - dual.x[nf : 2 * nf]
                    offset = dual.x[-1]
                    lim = offset + cert @ s - e * np.abs(cert).sum()
                    assert (offset + r @ cert - cost).max() < 1e-7
                    out.writerow([d, len(b), e, max(0, lim)])
                    if e == 0.005:
                        p = lp(
                            cost, np.r_[r.T, -r.T], np.r_[s, -s] + e, [np.ones(len(cost))], [1.0]
                        )
                        assert abs(p.fun - lim) < 1e-7 and abs(p.x @ r - s).max() <= e + 1e-7
                        certificates.append(
                            dict(
                                instrument=d,
                                bands=b,
                                weights=cert.tolist(),
                                intercept=offset,
                                fraction=p.fun,
                                recipe=labels(name, p.x),
                                measured=s.tolist(),
                                fit=(p.x @ r).tolist(),
                            )
                        )
    (D / "minimum_proof.json").write_text(json.dumps(certificates, indent=2))


if __name__ == "__main__":
    run()
