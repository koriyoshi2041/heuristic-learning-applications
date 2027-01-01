"""Learn a local mesh correction on the first peak-oriented bridge only."""

import run, numpy as np, csv


def get_ratio():
    g = {}
    for r in csv.DictReader(open("check/positions.csv")):
        if r["layout"] == "repair" and r["contact"] == "shared" and r["load"] == "point":
            g[int(r["refine"]), float(r["x"])] = float(r["compliance"])
    ratio = np.array([g[2, x] / g[1, x] for x in range(73)])
    np.savetxt(
        "correction.csv",
        np.c_[np.arange(73), ratio],
        fmt=["%d", "%.12f"],
        delimiter=",",
        header="x,ratio2to1",
        comments="",
    )
    return ratio


if __name__ == "__main__":
    ratio = get_ratio()
    # Extrapolate to an additional three quarters of the observed discrepancy.
    factor = 1 + 1.75 * (ratio - 1)

    def cost(t):
        q = t * factor
        return q.max(axis=-1) + 0.08 * (2 * q.sum(axis=-1) - q[..., -1]) / 145

    run.WEIGHT = 0.08
    run.cost = cost
    z = run.improve(run.read("repair"), 55, "firm")
    run.display(z)
