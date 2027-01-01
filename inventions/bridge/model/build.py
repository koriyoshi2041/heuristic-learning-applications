"""Construct the exact grid boundary and a manifold extrusion. Standard Python only."""

from collections import Counter
import csv, zipfile, xml.etree.ElementTree as ET
from pathlib import Path

d = Path(__file__).resolve().parent
s = 1.25
h = 5.0


def make(name):
    a = list(csv.reader((d.parent / "layouts" / (name + ".csv")).open()))
    assert len(a) == 24 and set(map(len, a)) == {144}
    cells = [(x, y) for y, row in enumerate(a[::-1]) for x, v in enumerate(row) if int(v)]
    edges = set()
    faces = []
    points = {}

    def add(p, z):
        key = (s * p[0], s * p[1], z)
        return points.setdefault(key, len(points))

    def surface(p):
        faces.extend([(p[0], p[1], p[2]), (p[2], p[3], p[0])])

    for x, y in cells:
        v = [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]
        surface([add(p, h) for p in v])
        surface([add(p, 0) for p in v[::-1]])
        for p, q in zip(v, v[1:] + v[:1]):
            if (q, p) in edges:
                edges.remove((q, p))
            else:
                edges.add((p, q))
    for p, q in sorted(edges):
        surface([add(p, 0), add(q, 0), add(q, h), add(p, h)])
    nxt = dict(edges)
    assert len(nxt) == len(edges)
    paths = []
    twice = 0
    while nxt:
        p = min(nxt)
        q = p
        path = []
        while True:
            path.append(q)
            q = nxt.pop(q)
            if q == p:
                break
        twice += sum(x * v - u * y for (x, y), (u, v) in zip(path, path[1:] + path[:1]))
        r = []
        for i, p in enumerate(path):
            t, u = path[i - 1], path[(i + 1) % len(path)]
            if t[0] != u[0] and t[1] != u[1]:
                r.append(p)
        paths.append("M" + " L".join("%g %g" % (s * x, s * (24 - y)) for x, y in r) + " Z")
    assert twice == 2 * len(cells)
    (d / (name + ".svg")).write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="30mm" viewBox="0 0 180 30"><path fill="#122c3c" fill-rule="evenodd" d="'
        + " ".join(paths)
        + '"/></svg>'
    )
    ct = '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'
    rel = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" Target="/3D/3dmodel.model"/></Relationships>'
    model = (
        '<model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" unit="millimeter" xml:lang="en-US"><resources><object id="1" type="model" name="'
        + name
        + '"><mesh><vertices>'
    )
    model += "".join('<vertex x="%g" y="%g" z="%g"/>' % p for p in points)
    model += "</vertices><triangles>" + "".join(
        '<triangle v1="%d" v2="%d" v3="%d"/>' % f for f in faces
    )
    model += '</triangles></mesh></object></resources><build><item objectid="1"/></build></model>'
    p = d / (name + ".3mf")
    with zipfile.ZipFile(p, "w") as z:
        for path, content in [
            ("[Content_Types].xml", ct),
            ("_rels/.rels", rel),
            ("3D/3dmodel.model", model),
        ]:
            z.writestr(zipfile.ZipInfo(path), content, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(p) as z:
        m = ET.fromstring(z.read("3D/3dmodel.model"))
    pts = [tuple(float(t.get(a)) for a in "xyz") for t in m.findall(".//{*}vertex")]
    counts = Counter()
    V = 0
    for t in m.findall(".//{*}triangle"):
        i, j, k = [int(t.get("v" + x)) for x in "123"]
        counts.update([(i, j), (j, k), (k, i)])
        (x, y, z), (u, v, w), (l, b, c) = pts[i], pts[j], pts[k]
        V += x * (v * c - w * b) - y * (u * c - w * l) + z * (u * b - v * l)
    assert all(counts[(j, i)] == n == 1 for (i, j), n in counts.items())
    assert abs(V / 6 - len(cells) * s * s * h) < 1e-6
    assert 2 * (2 - len(paths)) == len(points) - len(counts) // 2 + len(faces)
    return name, len(cells), len(paths) - 1, len(points), len(faces), len(counts) // 2, V / 6


if __name__ == "__main__":
    with (d / "audit.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow("design cells holes vertices faces edges volume_mm3".split())
        for n in ["guarded", "repair", "firm", "balanced"]:
            w.writerow(make(n))
