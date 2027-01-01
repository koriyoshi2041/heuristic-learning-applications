"""Match the complete path used for the alphabet problem and choose the physical writing interval separately."""

from fit import *
from score import link_metric as lm
from functools import lru_cache
from scipy.optimize import least_squares


@lru_cache(None)
def task(l):
    return lm.prepare(targets[l])


def oriented(l, D):
    t = task(l)[0]
    z = lm.uniform(lm.full_solution(D, l))
    z = z - z.mean()
    t = t - t.mean()
    idx, w = alignment(z, t, True)
    r = np.angle(w)
    x = D[l + "_x0"]
    c, s = np.cos(r), np.sin(r)
    E = dict(D)
    E[l + "_x0"] = x @ np.array([[c, s], [-s, c]])
    E[l + "_angles"] = E[l + "_angles"] + r
    return E


def angle_only(l, D):
    if l in "ABDOQP":
        E = dict(D)
        E[l + "_angles"] = np.array([0.0, 2 * np.pi])
        return E
    a, x, b, t = read(l, D)
    top, p = param(a, x, b, t)
    goal = sampleN(target(l), False, 200)
    goal -= goal.mean()

    def obj(u):
        p[-2:] = u
        y, J, _, _ = solve_j(p, top, 600, 0)
        return fit_curve(y, J[:, :, -2:], goal, False, 0)

    p[-1] = min(p[-1], np.pi * 2 - 1e-9)
    ret = least_squares(
        lambda u: obj(u)[0],
        p[-2:].copy(),
        jac=lambda u: obj(u)[1],
        bounds=([-40, 0.1], [40, 2 * np.pi]),
        max_nfev=35,
        ftol=1e-9,
    )
    E = dict(D)
    E[l + "_angles"] = np.array([ret.x[0], sum(ret.x)])
    return E


def evaluate(l, D):
    cd, od, *_ = lm.score(lm.full_solution(D, l), task(l))
    return np.array([cd, od, *assess(l, D), check(l, D, 4096)[1][0]])


def build(l, options, sine, full, old=data, trace=None):
    work, p, info = improve(l, old, opts=options, sine=sine, full=full, trace=trace)
    if solve_j(p, param(*read(l, old))[0], 4, 12000) is None:
        work, p, info = improve(
            l, old, opts=(*options[:3], 2048, options[4]), sine=sine, full=full, trace=trace
        )
        if solve_j(p, param(*read(l, old))[0], 4, 12000) is None:
            return old, [0, 0, -1]
    if full:
        work[l + "_angles"] = old[l + "_angles"]
    return oriented(l, angle_only(l, work)), info


def put(l, E, D):
    for k in ("A", "node_types", "x0", "angles"):
        E[l + "_" + k] = D[l + "_" + k]


if __name__ == "__main__":
    E = dict(data)
    U = dict(data)
    rows = []
    for l in sys.argv[1] if len(sys.argv) > 1 else "KNGXWRABCEIDFJLMOPQSTUVYHZ":
        print(l, "old", np.round(evaluate(l, data), 5))
        for isfull in (True, False):
            R, info = build(l, (175, 260, 360, 560, 0.0), 0.046, isfull, trace=rows)
            print(l, "full" if isfull else "part", np.round(evaluate(l, R), 5), info[-1])
            put(l, E if isfull else U, R)
        for k, D in [("full", E), ("ink", U)]:
            np.savez("work/" + k + ".npz", **D)
    with open("work/steps.csv", "w") as f:
        csv.writer(f).writerows(rows)
