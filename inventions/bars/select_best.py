"""Choose a deployable set using both released tests and a fixed-size pen-path test."""

from original import *


def packed(E):
    return {
        k: v
        for k, v in E.items()
        if k.endswith(("_x0", "_angles", "_A", "_node_types")) or k == "letters"
    }


if __name__ == "__main__":
    E = packed(data)
    full = dict(np.load("work/full.npz"))
    branches = dict(np.load("work/variants.npz"))
    K = dict(np.load("work/finalK1.npz"))
    rows = list(csv.DictReader(open("work/combine.csv")))
    with open("choices.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(["letter", "choice", "cd", "od", "cd_mm", "rms_mm", "haus_mm", "sine"])
        for l in targets:
            lines = {
                r["method"]: np.array(
                    [float(r[j]) for j in ("cd", "od", "mmcd", "rms", "haus", "sin")]
                )
                for r in rows
                if r["letter"] == l
            }
            if "old" not in lines:
                raise ValueError(l)
            for tag in ["full", "ink"]:
                if tag in lines and np.allclose(lines[tag], lines["old"], rtol=1e-10, atol=1e-10):
                    del lines[tag]
            if l not in "KNGXWRABCEIDFJLMOP":
                lines["full"] = evaluate(l, full)
            if l == "K":
                lines["polish"] = evaluate(l, K)
            o = lines["old"]

            def cost(name):
                v = lines[name]
                if name != "old" and v[-1] < 0.022:
                    return 1e6
                a = v[:5] / o[:5]
                return (
                    a @ np.array([0.34, 0.16, 0.1, 0.26, 0.14])
                    + 0.30 * max(1, a[0], a[1], a[3])
                    + 0.022 * max(0, 1 - v[-1] / 0.075)
                )

            key = min((k for k in lines if k != "ink"), key=cost)
            if key == "full":
                put(l, E, full)
            elif key == "polish":
                put(l, E, K)
            elif key != "old":
                E[l + "_x0"] = branches[key + l + "p"]
                E[l + "_angles"] = branches[key + l + "a"]
            w.writerow([l, key, *lines[key]])
            print(l, key, np.round(lines[key][:4], 5))
    np.savez("novel.npz", **E)
    np.savez("alternatives.npz", **branches)
    for k in ["ink", "full"]:
        np.savez(k + ".npz", **packed(dict(np.load("work/" + k + ".npz"))))
