from discover import *


def refine(tr, initial):
    keys, G = gram(tr)
    record = []
    for removed in initial:
        if removed not in ["uv", "v²"]:
            continue
        for candidate in keys:
            if not candidate.startswith(removed + "*"):
                continue
            active = [k for k in initial if k != removed] + [candidate]
            idx = [keys.index(k) for k in active]
            g = G[np.ix_(idx, idx)]
            c = np.r_[1.0, np.linalg.solve(g[1:, 1:], -g[1:, 0])]
            record.append(
                (
                    float(np.sqrt(c @ g @ c)),
                    removed,
                    candidate,
                    dict(zip(active, c.tolist())),
                )
            )
    return sorted(record)


def diagnose(tr, f):
    a = tr[1]
    keys, X = series(a)
    rest = sum(X[:, keys.index(k)] * c for k, c in f.items() if k != "uv")
    speed = a[:, 4] * a[:, 5]
    phi = np.cos(a[:, 2] - a[:, 3])
    return [
        (int(m.sum()), float(np.polyfit(speed[m], -rest[m], 1)[0]))
        for m in (phi > 0.5, phi < -0.5)
    ]


if __name__ == "__main__":
    tr, _ = parts()
    f = search(tr, 4, "sum")
    print("base", f, "near/far", diagnose(tr, f))
    a = refine(tr, f)
    print("candidate count", len(a))
    for r in a[:4]:
        print(r)
