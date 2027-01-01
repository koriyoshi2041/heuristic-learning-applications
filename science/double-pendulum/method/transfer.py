"""Ablate the structure and re-fit the four coefficients with simulated training states."""

from test import *


def refit(tr, terms):
    k, g = gram(tr)
    pos = [k.index(t) for t in terms]
    G = g[np.ix_(pos, pos)]
    return dict(zip(terms, np.r_[1.0, np.linalg.solve(G[1:, 1:], -G[1:, 0])].tolist()))


if __name__ == "__main__":
    real, te = parts()
    learned = refine(real, search(real, 4, "sum"))[0][-1]
    tr, sim_te = parts("double_pend_h_1")
    print("Selected from 24 simulated edits", refine(tr, search(tr, 4, "sum"))[0][-1])
    print("Re-fit the real formula on simulation", refit(tr, list(learned)))
    for name, c, s in [
        ("sim fixed", learned, sim_te),
        ("sim refit", refit(tr, list(learned)), sim_te),
        (
            "drop angle keep coefficients",
            {k.split("*")[0]: v for k, v in learned.items()},
            te,
        ),
        ("real revision", learned, te),
    ]:
        print(name)
        for a in s:
            i, j, q, err = predict(a, c)
            print(len(i), err.mean(), evaluate(a, c))
