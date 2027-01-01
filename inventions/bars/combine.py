from original import *


def refine(l, D, sine, mix, cd, cycles=135):
    work, p, info = improve(l, D, opts=(cycles, 352, 534, 400, cd), sine=sine, mix=mix)
    if solve_j(p, param(*read(l, D))[0], 4, 14000) is None:
        return D, -1
    return oriented(l, angle_only(l, work)), info[-1]


if __name__ == "__main__":
    D = dict(np.load("work/full.npz"))
    U = dict(np.load("work/ink.npz"))
    # Match the seed snapshot used when this sweep began.
    for key in "QSTUVYHZ":
        put(key, D, data)
        put(key, U, data)
    want = sys.argv[1] if len(sys.argv) > 1 else "KNGXWREABZHSMCIFDOPQJTUVYL"
    output = {}
    with open("work/combine.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(["letter", "method", "cd", "od", "mmcd", "rms", "haus", "sin", "iter"])
        for l in want:
            for tag, x in [("old", data), ("full", D), ("ink", U)][: 2 if l in "ABDOQP" else 3]:
                w.writerow([l, tag, *evaluate(l, x), 0])
            for tag, origin, sine, mix, cd in [
                ("both", D, 0.043, 0.8, 0.45),
                ("start", data, 0.034, 1.65, 0.3),
                ("angle", D, 0.075, 0.42, 0.35),
            ]:
                if l in "ABDOQP" and tag == "start":
                    continue
                E, count = refine(l, origin, sine, mix, cd)
                vals = evaluate(l, E)
                print(l, tag, np.round(vals, 5), count)
                w.writerow([l, tag, *vals, count])
                f.flush()
                output[tag + l + "p"] = E[l + "_x0"]
                output[tag + l + "a"] = E[l + "_angles"]
            np.savez("work/variants.npz", **output)
