"""Independent replay with integer planar geometry. Python standard library only."""

from pathlib import Path
from functools import cmp_to_key
from collections import defaultdict
from itertools import combinations
import argparse, csv, hashlib, json, os, sys

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent


class Invalid(ValueError):
    pass


def require(condition, error):
    if not condition:
        raise Invalid(error)


def edge(a, b):
    return (a, b) if a < b else (b, a)


def triangle(a, b, c):
    return tuple(sorted((a, b, c)))


def orient(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def hull(points):
    # Retain even collinear vertices on the convex boundary.
    order = sorted(range(len(points)), key=points.__getitem__)

    def side(vertices):
        s = []
        for v in vertices:
            while len(s) > 1 and orient(points[s[-2]], points[s[-1]], points[v]) < 0:
                s.pop()
            s.append(v)
        return s[:-1]

    return side(order) + side(reversed(order))


def incidence(faces):
    data = defaultdict(list)
    for a, b, c in faces:
        data[a, b].append(c)
        data[a, c].append(b)
        data[b, c].append(a)
    return data


class Geometry:
    def __init__(self, obj):
        x, y = obj["points_x"], obj["points_y"]
        require(type(x) is list and type(y) is list and len(x) == len(y) >= 3, "coordinate count")
        require(all(type(v) is int for v in x + y), "non-integer coordinates")
        self.p = p = list(zip(x, y))
        self.n = n = len(p)
        require(len(set(p)) == n, "coincident vertices")
        h = hull(p)
        self.boundary = {edge(a, b) for a, b in zip(h, h[1:] + h[:1])}
        self.area = sum(orient((0, 0), p[a], p[b]) for a, b in zip(h, h[1:] + h[:1]))
        require(self.area > 0 and len(set(h)) == len(h), "degenerate hull")
        self.count = 3 * n - 3 - len(h)
        self.face_count = 2 * n - 2 - len(h)
        require(
            type(obj["triangulations"]) is list and len(obj["triangulations"]) >= 2, "input count"
        )
        self.sources = [self.embed(self.parse(t)) for t in obj["triangulations"]]

    def parse(self, ls):
        require(type(ls) is list, "edges must be a list")
        out = set()
        for row in ls:
            require(
                type(row) is list
                and len(row) == 2
                and all(type(v) is int and 0 <= v < self.n for v in row),
                "malformed edge",
            )
            a, b = row
            require(a != b, "loop edge")
            e = edge(a, b)
            require(e not in out, f"duplicate edge {e}")
            out.add(e)
        return out

    def crosses(self, a, b, c, d):
        p = self.p
        return (
            orient(p[a], p[b], p[c]) * orient(p[a], p[b], p[d]) < 0
            and orient(p[c], p[d], p[a]) * orient(p[c], p[d], p[b]) < 0
        )

    def embed(self, edges):
        # Geometric audit before replay and again on the common output.
        p = self.p
        require(len(edges) == self.count and self.boundary <= edges, "edge count or hull mismatch")
        adj = [[] for _ in p]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
            (x, y), (u, v) = p[a], p[b]
            lo, hi = sorted([x, u])
            bot, top = sorted([y, v])
            for i, (s, t) in enumerate(p):
                if i not in (a, b) and lo <= s <= hi and bot <= t <= top:
                    require(orient(p[a], p[b], p[i]) != 0, f"vertex {i} lies on edge {a, b}")
        for (a, b), (c, d) in combinations(edges, 2):
            if a not in (c, d) and b not in (c, d) and self.crosses(a, b, c, d):
                raise Invalid(f"crossing edges {a, b} and {c, d}")
        # Each directed edge is followed clockwise around its terminal vertex.
        nxt = {}
        for v, neigh in enumerate(adj):
            require(len(neigh) >= 2, "unused vertex")
            x, y = p[v]

            def half(w):
                return 0 if p[w][1] > y or (p[w][1] == y and p[w][0] > x) else 1

            def cmp(i, j):
                return half(i) - half(j) or -orient(p[v], p[i], p[j])

            neigh.sort(key=cmp_to_key(cmp))
            for i, u in enumerate(neigh):
                nxt[u, v] = neigh[i - 1]
        faces = set()
        for (u, v), w in nxt.items():
            if orient(p[u], p[v], p[w]) > 0:
                require(nxt[v, w] == u and nxt[w, u] == v, "non-triangular bounded face")
                faces.add(triangle(u, v, w))
            else:
                require(edge(u, v) in self.boundary, "open internal edge")
        require(len(faces) == self.face_count, "face count")
        data = incidence(faces)
        require(
            data.keys() == edges
            and all(len(data[k]) == (1 if k in self.boundary else 2) for k in edges),
            "invalid face incidences",
        )
        require(
            sum(abs(orient(p[a], p[b], p[c])) for a, b, c in faces) == self.area,
            "triangle coverage",
        )
        return frozenset(faces)

    def step(self, faces, round_edges):
        changes = self.parse(round_edges)
        require(changes, "empty round")
        links = incidence(faces)
        consumed = set()
        created = set()
        diagonals = set()
        for a, b in changes:
            opp = links.get((a, b), ())
            require(len(opp) == 2, f"{a, b} missing or on boundary")
            c, d = opp
            require(self.crosses(a, b, c, d), f"{a, b} quadrilateral not strictly convex")
            t, u = triangle(a, b, c), triangle(a, b, d)
            require(t not in consumed and u not in consumed, "two flips share a triangle")
            consumed.update((t, u))
            k = edge(c, d)
            require(k not in links and k not in diagonals, "repeated replacement diagonal")
            diagonals.add(k)
            created.update((triangle(a, c, d), triangle(b, c, d)))
        # The disjoint convex pairs preserve exactly the occupied area.
        result = (faces - consumed) | created
        require(len(result) == len(faces), "face lost or duplicated")
        return result

    def replay(self, paths):
        require(type(paths) is list and len(paths) == len(self.sources), "wrong number of paths")
        center = None
        counts = []
        for i, (f, seq) in enumerate(zip(self.sources, paths)):
            require(type(seq) is list, "path must be a list")
            for j, edges in enumerate(seq):
                try:
                    f = self.step(f, edges)
                except Invalid as e:
                    raise Invalid(f"input {i}, round {j}: {e}") from e
                counts.append(len(edges))
            if center is None:
                center = f
            require(center == f, f"input {i} reaches a different center")
        es = set(incidence(center))
        require(self.embed(es) == center, "center reconstruction")
        return dict(
            rounds=len(counts),
            flips=sum(counts),
            max_parallel=max(counts, default=0),
            depths=" ".join(str(len(q)) for q in paths),
        ), es


def read(path):
    return json.loads(path.read_bytes())


def choose_input(uid, show, verify_manifest):
    for dirname in ("contest", "instances"):
        f = ROOT / "work" / dirname / (uid + ".json")
        if f.is_file():
            if uid in verify_manifest:
                require(
                    hashlib.sha256(f.read_bytes()).hexdigest() == verify_manifest[uid],
                    "original checksum",
                )
            return read(f), dirname
    require(uid in show, "missing original and show.json fallback")
    return show[uid], "show.json"


def handle(file, show, manifest):
    uid = file.name.removesuffix(".solution.json")
    row = {"instance_uid": uid, "status": "FAIL"}
    try:
        obj, row["input"] = choose_input(uid, show, manifest)
        sol = read(file)
        require(obj["instance_uid"] == uid == sol["instance_uid"], "identifier mismatch")
        require(sol["content_type"] == "CGSHOP2026_Solution", "wrong content type")
        require(
            obj.get("content_type", "CGSHOP2026_Instance") == "CGSHOP2026_Instance",
            "wrong input type",
        )
        geom = Geometry(obj)
        row.update(n=geom.n, m=len(geom.sources))
        post, target = geom.replay(sol["flips"])
        row.update(post)
        if "score" in sol.get("meta", {}):
            require(sol["meta"]["score"] == post["rounds"], "meta.score")
        if "objective_value" in sol:
            require(sol["objective_value"] == post["rounds"], "objective value")
        row.update(final_ok=1, center_edges=len(target))
        record = read(file.with_name(uid + ".record.json"))
        require(geom.parse(record["target"]) == target, "target mismatch")
        pre, initial = geom.replay(record["initial_paths"])
        row.update(
            initial_ok=1,
            initial_rounds=pre["rounds"],
            initial_flips=pre["flips"],
            initial_depths=pre["depths"],
            same_center=int(initial == target),
            saved=pre["flips"] - post["flips"],
        )
        require(pre["rounds"] == post["rounds"], "different initial and final round totals")
        require(post["depths"] == pre["depths"], "different per-input round counts")
        if record.get("calls"):
            last = record["calls"][-1]
            if "found" in last:
                require(post["flips"] == last["found"], "logged final flip count")
        if uid in show:
            entry = show[uid]
            for key in ["points_x", "points_y", "triangulations"]:
                require(entry[key] == obj[key], f"show input {key}")
            if "center" in entry:
                require(geom.parse(entry["center"]) == target, "show center")
            if "paths" in entry:
                require(entry["paths"] == sol["flips"], "show paths mismatch")
        row["status"] = "OK"
    except (Invalid, KeyError, TypeError, IndexError, AttributeError, OSError, ValueError) as e:
        row["error"] = str(e)
    return row


def test():
    g = Geometry(
        dict(
            points_x=[0, 3, 4, 2, 0],
            points_y=[0, 0, 2, 4, 2],
            triangulations=[
                [[0, 1], [1, 2], [2, 3], [3, 4], [4, 0], [0, 2], [0, 3]],
                [[0, 1], [1, 2], [2, 3], [3, 4], [4, 0], [1, 3], [0, 3]],
            ],
        )
    )
    valid = [[[[2, 0]]], []]
    assert g.replay(valid)[0]["flips"] == 1
    invalid = [
        [],
        [[], []],
        [[[[0, 2], [0, 3]]], []],
        [[[[0, 2], [2, 0]]], []],
        [[[[0, 1]]], []],
        [[[[0, 5]]], []],
        [[[[1, 3]]], []],
        [[[]], []],
    ]
    for q in invalid:
        try:
            g.replay(q)
        except Invalid:
            continue
        raise AssertionError(q)
    # Nonconvex pairs, a legal simultaneous pair and a boundary subdivision.
    sub = Geometry(
        dict(
            points_x=[0, 3, 3, 0, 1],
            points_y=[0, 0, 3, 3, 0],
            triangulations=[[[0, 4], [4, 1], [1, 2], [2, 3], [3, 0], [4, 2], [4, 3]]] * 2,
        )
    )
    assert sub.replay([[], []])[0]["rounds"] == 0
    concave = Geometry(
        dict(
            points_x=[0, 5, 1, 1],
            points_y=[0, 0, 5, 1],
            triangulations=[[[0, 1], [1, 2], [2, 0], [0, 3], [1, 3], [2, 3]]] * 2,
        )
    )
    try:
        concave.replay([[[[0, 3]]], []])
    except Invalid:
        pass
    else:
        raise AssertionError("nonconvex quadrilateral")
    together = Geometry(
        dict(
            points_x=[0, 2, 3, 2, 0, -1],
            points_y=[0, 0, 1, 2, 2, 1],
            triangulations=[
                [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 0], [0, 2], [0, 3], [0, 4]],
                [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 0], [1, 3], [0, 3], [3, 5]],
            ],
        )
    )
    pair = together.replay([[[[0, 2], [0, 4]]], []])[0]
    assert pair["flips"] == 2 and pair["rounds"] == 1
    print("Integer geometry and malformed-sequence tests passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        test()
        return
    manifest = ROOT / "sources" / "contest_manifest.csv"
    expected = (
        {row["instance_uid"]: row["sha256"] for row in csv.DictReader(manifest.open())}
        if manifest.is_file()
        else {}
    )
    fallback = ROOT / "show.json"
    show = {p["instance_uid"]: p for p in read(fallback)} if fallback.is_file() else {}
    files = sorted((ROOT / "solutions").glob("*.solution.json"))
    require(files, "no solution files found")
    rows = [handle(f, show, expected) for f in files]
    keys = "instance_uid,input,n,m,status,final_ok,initial_ok,rounds,initial_rounds,flips,initial_flips,saved,max_parallel,center_edges,same_center,depths,initial_depths,error".split(
        ","
    )
    with (BASE / "results.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, keys)
        writer.writeheader()
        writer.writerows(rows)
    errors = [r for r in rows if r["status"] != "OK"]
    print("Valid solution pairs", len(rows) - len(errors), "of", len(rows))
    for row in errors:
        print(row["instance_uid"], row.get("error"))
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    if hasattr(os, "nice"):
        os.nice(10)
    main()
