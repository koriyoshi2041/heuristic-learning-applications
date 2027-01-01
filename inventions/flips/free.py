"""Conditional optimum -> exact global tie-break by complete allocation search."""

from program import Family, ROOT, json
from route import master
import csv, sys

sys.path.insert(0, str(ROOT / "check"))
from verify import Geometry


def run(obj):
    b = Family(obj)
    v, (target, paths) = b.optimum()
    k = len(paths)
    assert sum(map(len, paths)) == v
    x = list(map(len, paths))
    initial = sum(len(s) for path in paths for s in path)
    c, p = b.solve(list(range(k)), x, tight=True)
    first = b.log[-1]["found"]
    if k == 2:
        # Every route can split anywhere including at the balanced midpoint.
        res = [(first, x, (c, p))]
    else:
        res = []
        master(b, b.metric, v, res)
    work, z, (C, P) = min(res, key=lambda q: q[0])
    L = json.loads(json.dumps([C, P]))
    g = Geometry(obj)
    stat, t = g.replay(L[1])
    assert stat["flips"] == work and t == g.parse(L[0]) and sum(z) == v
    print(b.uid, v, first, work, len(res), flush=True)
    return dict(
        uid=b.uid,
        rounds=v,
        initial=initial,
        fixed=first,
        reassigned=work,
        types=len(res),
        old=x,
        new=z,
        center=C,
        paths=P,
        allocations=[[w, r] for w, r, _ in res],
    )


def write(dataset, items):
    rows = []
    for obj in items:
        result = run(obj)
        rows.append(result)
        path = ROOT / "allocation" / dataset
        path.with_suffix(".json").write_text(json.dumps(rows, separators=(",", ":")))
        with path.with_suffix(".csv").open("w") as f:
            w = csv.DictWriter(
                f,
                fieldnames="uid rounds initial fixed reassigned types old new".split(),
                extrasaction="ignore",
            )
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    (ROOT / "allocation").mkdir(exist_ok=True)
    for dataset in sys.argv[1:]:
        if dataset == "original":
            items = [
                t["instance"] for t in json.loads((ROOT / "check/unseen.json").read_text())["cases"]
            ]
        else:
            items = [
                t
                for t in json.loads((ROOT / "show.json").read_text())
                if dataset in t["instance_uid"]
            ]
        write(dataset, items)
