"""Moon train, Z-up in mm. Mesh and kinematic validation require no internet."""

import os, sys

for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[k] = "1"
sys.dont_write_bytecode = True
from pathlib import Path
import json, csv, math, itertools, zipfile
import numpy as np, shapely as sh, trimesh as tm
from shapely.geometry import Polygon, Point, LineString
from shapely.affinity import rotate
from math import cos, sin, atan2, acos, tan, pi, sqrt, dist

p = Path(__file__).resolve().parent
sys.path.insert(0, str(p.parent))
from gear import speeds, contact

g = json.loads((p.parent / "geometry.json").read_text())
O, A, B = [tuple(g[k]) for k in "OAB"]
D = (-41.5, 0.0)
assert g["d"] == [27, 75, 20] and g["n"] == [89, 37, 103] and g["a"] == 63 and g["b"] == 20
axes = dict(O=O, A=A, B=B, D=D)
rps = list(map(float, speeds(g)))
assert abs(rps[-1] - 90000 / 2657753) < 1e-15
phi = [0.0, 0.0, atan2(B[1], B[0] - A[0]), atan2(-B[1], -B[0])]
palette = ["ce8243", "ddae5c", "20877e", "b65037", "627781", "46597c", "9ea5aa", "cfbc8d", "9b5541"]
parts = []
profiles = {}


def disk(center, r, N=24):
    return Point(center).buffer(r, quad_segs=N)


def add(name, ax, z0, z1, d, h, group, material, layer, shape=None, teeth=0, angle=0):
    pt = axes[ax]
    if shape is None:
        shape = disk(pt, d / 2)
    if h:
        shape = shape.difference(disk(pt, h / 2))
    assert shape.is_valid and shape.geom_type == "Polygon"
    parts.append(
        dict(
            name=name,
            axis=ax,
            x_mm=pt[0],
            y_mm=pt[1],
            z0=z0,
            z1=z1,
            od_mm=d,
            bore_mm=h,
            group=group,
            color=palette[material],
            layer=layer,
            teeth=teeth,
            angle_deg=math.degrees(angle),
        )
    )
    profiles[name] = shape


def cog(n, xy, angle):
    # Each tooth is 0.04 mm thinner at the pitch circle than the nominal tooth.
    rp = n / 2
    phi = pi / 9
    rb = rp * cos(phi)
    r0 = rp - 1.25
    ra = rp + 1

    def flank(r):
        t = acos(min(1, rb / r))
        return pi / (2 * n) + tan(phi) - phi - tan(t) + t - 0.02 / rp

    pts = []
    radii = [r0] if r0 < rb else []
    radii += list(np.linspace(max(r0, rb), ra, 11))
    for j in range(n):
        a = angle + j * 2 * pi / n
        side = [(r, a - flank(r)) for r in radii]
        ring = side + [(ra, a)] + [(r, a + flank(r)) for r in radii[::-1]] + [(r0, a + pi / n)]
        pts.extend((xy[0] + r * cos(q), xy[1] + r * sin(q)) for r, q in ring)
    shape = Polygon(pts)
    if n >= 37:
        count = 6 if n > 40 else 4
        radius = rp * 0.235
        orbit = rp * 0.602
        for j in range(count):
            a = angle + 2 * pi * j / count
            shape = shape.difference(
                disk((xy[0] + orbit * cos(a), xy[1] + orbit * sin(a)), radius, 12)
            )
    return shape


pairs = []
for i, (u, v, z, a, b, h1, h2) in enumerate(
    [
        ("D", "O", 0, 20, 63, 6.02, 9.00),
        ("O", "A", 7, 27, 89, 9.0, 9.0),
        ("A", "B", 11, 75, 37, 9.0, 9.0),
        ("B", "O", 15, 20, 103, 9.0, 6.02),
    ]
):
    assert abs(dist(axes[u], axes[v]) - (a + b) / 2) < 1e-8
    pair = []
    for j, (ax, n, h, ang) in enumerate([(u, a, h1, phi[i]), (v, b, h2, phi[i] + pi + pi / b)]):
        name = f"G{i}{ax}_{n}T"
        add(name, ax, z, z + 3, n + 2, h, i + j, i + j, i * 2, cog(n, axes[ax], ang), n, ang)
        pair.append(parts[-1])
    pairs.append(pair)
# Plate outlines are a constant-width triangular frame and a wider central boss.
for z, layer, h in [(4, 1, 9.01), (19, 7, 6.025)]:
    body = LineString([O, A, B, O]).buffer(4.5, quad_segs=24).union(disk(O, 8.0))
    for xy in [A, B]:
        body = body.difference(disk(xy, 2.51))
    add(f"C{z}_carrier", "O", z, z + 2, 0, h, 5, 5, layer, body)
add("input_shaft", "D", -9, 3, 6, 0, 0, 6, 0)
add("stationary_spine", "O", -3, 35, 6, 0, 4, 6, 6)
add("lower_retainer", "O", -1.6, -0.10, 11, 6.02, 4, 8, -1)
add("sun_sleeve", "O", 0, 10, 8.98, 6.025, 1, 1, 1)
add("lower_thrust", "O", 3.05, 3.95, 12, 9.12, 5, 7, 1)
add("upper_thrust", "O", 6.05, 6.95, 12, 9.12, 5, 7, 1)
add("spine_spacer", "O", 10.15, 15, 8.5, 6.02, 4, 4, 4)
add("top_thrust", "O", 18.05, 18.95, 11, 6.12, 5, 7, 7)
add("output_hub", "O", 21, 28, 12, 6.025, 5, 5, 7)
add("top_retainer", "O", 28.1, 30, 10.8, 6.02, 4, 8, 8)
for k, z, group in [("A", 7, 2), ("B", 11, 3)]:
    add(k + "_pin", k, 4, 21, 5, 0, 5, 6, 1)
    add(k + "_sleeve", k, z, z + 7, 8.98, 5.025, group, group, 3 if k == "A" else 5)
    add(k + "_bottom_spacer", k, 6.075, z - 0.075, 8, 5.14, 5, 7, 2)
    add(k + "_top_spacer", k, z + 7 + 0.075, 18.925, 6 if k == "A" else 8, 5.14, 5, 7, 6)


def mesh(name, z0, z1):
    poly = profiles[name]
    triangles = sh.get_parts(sh.constrained_delaunay_triangles(poly))
    points = sh.get_coordinates(triangles).reshape(-1, 4, 2)[:, :3]
    v, f = np.unique(points.reshape(-1, 2), axis=0, return_inverse=True)
    tri = f.reshape(-1, 3)
    piece = tm.creation.extrude_triangulation(v, tri, z1 - z0)
    piece.apply_translation([0, 0, z0])
    assert (
        piece.is_volume
        and piece.body_count == 1
        and abs(piece.volume - poly.area * (z1 - z0)) < 1e-5
    ), name
    return piece


def export():
    scene = tm.Scene()
    with open(p / "parts.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(parts[0]) + ["volume_mm3", "facets"])
        w.writeheader()
        for item in parts:
            k = item["name"]
            obj = mesh(k, item["z0"], item["z1"])
            w.writerow(dict(item, volume_mm3=obj.volume, facets=len(obj.faces)))
            obj.visual.face_colors = [*bytes.fromhex(item["color"]), 255]
            scene.add_geometry(obj, node_name=k, geom_name=k)
    scene.units = "mm"
    # For display files convert CAD Z-up/mm to glTF Y-up/m in vertex coordinates.
    scene.export(str(p / "core.3mf"))
    glb = scene.copy()
    for obj in glb.geometry.values():
        obj.apply_transform(tm.transformations.rotation_matrix(-pi / 2, [1, 0, 0]))
        obj.apply_scale(0.001)
        obj.units = "m"
    glb.export(str(p / "core.glb"))
    for suffix, scale in [("3mf", 1.0), ("glb", 0.001)]:
        saved = tm.load_scene(p / ("core." + suffix))
        assert len(saved.geometry) == len(parts)
        assert all(x.is_volume for x in saved.geometry.values()), suffix
        assert (
            abs(
                sum(x.volume for x in saved.geometry.values()) / scale**3
                - sum(x.volume for x in scene.geometry.values())
            )
            < 0.1
        )
    return scene


if __name__ == "__main__":
    scene = export()
    print(len(parts), "solid parts", scene.bounds, scene.volume)
