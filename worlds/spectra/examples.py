from engine import *
import csv, json


def labels(n, l):
    return {str(n[i]): float(l[i]) for i in np.flatnonzero(l > 1e-8)}


def mimic(m, v, b):
    y = m[:, ix(b)].T
    z = np.r_[v[ix(b)], -v[ix(b)]]
    r = lp(
        np.r_[np.zeros(len(m)), 1.0],
        np.c_[np.r_[y, -y], -np.ones(len(z))],
        z,
        [np.r_[np.ones(len(m)), 0.0]],
        [1.0],
    )
    return r.fun, r.x[:-1]


def fixed():
    choices = json.loads((D / "choices.json").read_text())
    result = {}
    m = A[EXT]
    n = N[EXT]
    for f in [0.1, 0.2]:
        v = f * MAPLE + (1 - f) * FRESH
        for key, b in choices.items():
            e, t = mimic(m, v, b)
            result[f"{key}_{f}"] = {
                "channels": b,
                "min_error": e,
                "minerals": labels(n, t),
                "fake": (t @ m).tolist(),
                "true": v.tolist(),
            }
            print(
                "fixed",
                key,
                f,
                round(e, 6),
                labels(n, t) if f == 0.1 and key != "all" else "",
                flush=True,
            )
    (D / "basalt.json").write_text(json.dumps(result, indent=1) + "\n")


def inspect():
    result = {}
    for key, b in [
        ("anchors", RED),
        ("blue", RED + (460,)),
        ("largest-gap", RED + (460, 560)),
        ("refit1", RED + (750,)),
        ("refit", RED + (750, 640)),
    ]:
        m = A[DEV]
        n = N[DEV]
        f, l, r = fit(m, MAPLE, b)
        result[key] = dict(
            channels=b,
            maple=f,
            left=labels(n, l),
            right=labels(n, r),
            fake=(l @ m).tolist(),
            true=(r @ m + f * MAPLE).tolist(),
        )
        print(key, f, labels(n, l), labels(n, r), flush=True)
    (D / "steps.json").write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    inspect()
    if (D / "choices.json").exists():
        fixed()
