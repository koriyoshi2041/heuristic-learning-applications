"""Learn the same one-split program with more varied ground. Leave a rock class out."""

from follow import *


def fam(j):
    return str(N[j]).split(".")[1]


def newdev():
    first = sorted(set(i for i, j, f in cases(True)[0]))
    ids = [(i, j, f) for i in first for j in np.flatnonzero(select("ER")) for f in fractions]
    return ids, np.array([f * A[i] + (1 - f) * A[j] for i, j, f in ids])


def evaluate():
    dev, u = newdev()
    t, v = cases(False)
    init = reject(u, RED)
    d = np.stack([reject(u, RED + p) for p in pairs], axis=1)
    hist = [r for r in csv.DictReader((D / "follow.csv").open()) if r["set"] == "test"]
    labels = ["+".join(map(str, p)) for p in pairs]
    assert [str(N[i]) for i, j, f in t] == [r["vegetation"] for r in hist]
    valid = np.array([r["initial"] == "0" for r in hist])
    out = np.array([[int(r[k]) for k in labels] for r in hist])
    pred = np.full(len(t), -1)
    fix = pred.copy()
    g = np.array([fam(j) for i, j, f in dev])
    gt = np.array([fam(j) for i, j, f in t])
    rule = {}
    for typ in sorted(set(gt)):
        train = (g != typ) & ~init
        test = (gt == typ) & valid
        base, (wins, name, thr, a, b) = learn(u[train], d[train])
        x = features(v)[name]
        pred[test] = np.where(x[test] < thr, a, b)
        fix[test] = base
        rule[typ] = dict(
            fixed=labels[base],
            below=labels[a],
            above=labels[b],
            feature=name,
            cut=thr,
            dev_n=int(train.sum()),
            dev_best=wins,
            dev_fixed=int(d[train, base].sum()),
        )
        print(typ, rule[typ], flush=True)
    assert np.all(pred[valid] >= 0)
    ids = np.arange(len(t))
    res = out[ids, pred]
    with (D / "rework.csv").open("w") as h:
        w = csv.writer(h)
        w.writerow(
            [
                "veg",
                "geology",
                "f",
                "class",
                "adaptive",
                "fixed",
                "result",
                "fixed_result",
                "700+740",
                "690+720",
            ]
        )
        for r in ids[valid]:
            i, j, f = t[r]
            w.writerow(
                [
                    N[i],
                    N[j],
                    f,
                    gt[r],
                    labels[pred[r]],
                    labels[fix[r]],
                    res[r],
                    out[r, fix[r]],
                    out[r, 4],
                    out[r, 0],
                ]
            )
    for key, subset in [("pooled", valid)] + [
        (typ, (gt == typ) & valid) for typ in sorted(set(gt))
    ]:
        a = res[subset]
        ref = out[subset].T
        f = out[ids[subset], fix[subset]]
        print(
            key,
            len(a),
            "policy hits",
            a.sum(),
            "fixed",
            f.sum(),
            "all",
            ref.sum(1),
            "up",
            ((a == 1) & (ref == 0)).sum(1),
            "down",
            ((a == 0) & (ref == 1)).sum(1),
            flush=True,
        )
    (D / "rules.json").write_text(json.dumps(rule, indent=2) + "\n")


if __name__ == "__main__":
    evaluate()
