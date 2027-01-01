"""Occupancy-only Q4 replay for bridge/layouts. CSV row 0 is the upper rim."""

import os

for var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "MKL_NUM_THREADS",
    "BLIS_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[var] = "1"
import argparse, csv
from pathlib import Path
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu

OUT = Path(__file__).resolve().parent


def element(h):
    # x right, y upward. CCW order starts at bottom-left.
    corners = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], float)
    xy = (corners + 1) * (h / 2)
    nu = 0.3
    C = np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]]) / (1 - nu * nu)
    ke = np.zeros((8, 8))
    for xi, eta in corners / np.sqrt(3):
        sx, sy = corners.T
        d = np.array([sx * (1 + eta * sy), sy * (1 + xi * sx)]) / 4
        J = d @ xy
        gx, gy = np.linalg.solve(J, d)
        B = np.zeros((3, 8))
        B[0, ::2], B[1, 1::2] = gx, gy
        B[2, ::2], B[2, 1::2] = gy, gx
        ke += B.T @ C @ B * np.linalg.det(J)
    return (ke + ke.T) / 2


def corners(a):
    # a[0] is bottom. NW/SE or SW/NE exclusively occupied about (x,y).
    sw, se, nw, ne = a[:-1, :-1], a[:-1, 1:], a[1:, :-1], a[1:, 1:]
    iy, ix = np.nonzero((sw & ne & ~se & ~nw) | (nw & se & ~ne & ~sw))
    for y, x in zip(iy + 1, ix + 1):
        if a[y, x]:
            yield int(x), int(y), (y - 1, x - 1, 2), (y, x, 0)
        else:
            yield int(x), int(y), (y - 1, x, 3), (y, x - 1, 1)


def cut_cells(a):
    # Iterative Tarjan search on the edge-adjacency graph of material cells.
    H, W = a.shape
    edges = {}
    for i, j in zip(*np.nonzero(a)):
        edges[i, j] = [
            (p, q)
            for p, q in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1))
            if 0 <= p < H and 0 <= q < W and a[p, q]
        ]
    pre = {}
    low = {}
    cut = set()
    bridges = []
    for r in edges:
        if r in pre:
            continue
        parent = {r: None}
        children = 0
        pre[r] = low[r] = len(pre)
        stack = [(r, iter(edges[r]))]
        while stack:
            node, adj = stack[-1]
            v = next(adj, None)
            if v is not None:
                if v in pre:
                    if v != parent[node]:
                        low[node] = min(low[node], pre[v])
                    continue
                pre[v] = low[v] = len(pre)
                parent[v] = node
                if node == r:
                    children += 1
                stack.append((v, iter(edges[v])))
            else:
                stack.pop()
                p = parent[node]
                if p is None:
                    continue
                low[p] = min(low[p], low[node])
                if low[node] >= pre[p] and p != r:
                    cut.add(p)
                if low[node] > pre[p]:
                    bridges.append((node, p))
        if children >= 2:
            cut.add(r)
    return cut, bridges


def diagnose(a):
    H, W = a.shape
    edge, n4 = ndimage.label(a)
    diag, n8 = ndimage.label(a, np.ones((3, 3), int))
    contacts = list(corners(a))
    different = [
        (x, y, edge[u[:2]], edge[v[:2]]) for x, y, u, v in contacts if edge[u[:2]] != edge[v[:2]]
    ]
    # Constraint rank for rigid bodies (one body per edge-connected island).
    # Unit translations and a rotation about the origin at each body.
    rows = []

    def component(k, x, y):
        T = np.zeros((2, 3 * n4))
        T[:, 3 * k - 3 : 3 * k] = [[1, 0, -y / W], [0, 1, x / W]]
        return T

    if n4 < 256:
        for x, y, u, v in different:
            rows.extend(component(u, x, y) - component(v, x, y))
        if a[0, 0]:
            rows.extend(component(edge[0, 0], 0, 0))
        if a[0, -1]:
            rows.append(component(edge[0, -1], W, 0)[1])
        modes = 3 * n4 - (int(np.linalg.matrix_rank(np.array(rows))) if rows else 0)
    else:
        modes = None
    exposed = ~(np.r_[a[-1], False] | np.r_[False, a[-1]])
    cut, bridges = cut_cells(a)
    d = {
        "cells": int(a.sum()),
        "fraction": float(a.mean()),
        "edge_components": n4,
        "corner_components": n8,
        "unattached_to_supports": n8 - len({diag[0, 0], diag[0, -1]} - {0}),
        "corners": len(contacts),
        "between_components": len(different),
        "rigid_modes_shared": modes,
        "supports_present": int(a[0, 0] and a[0, -1]),
        "missing_top_edges": int((~a[-1]).sum()),
        "missing_top_nodes": int(exposed.sum()),
        "articulation_cells": len(cut),
        "single_edge_bridges": len(bridges),
    }
    return d, contacts, cut


def flexibility(a, refine, split, weak=None, select=None, mirror=False):
    # No nodes or DOFs assigned to empty regions. At a diagonal-only contact
    # give the upper incident element a second node at the same position.
    a = a.repeat(refine, 0).repeat(refine, 1)
    H, W = a.shape
    y, x = np.nonzero(a)
    nodes = (y * (W + 1) + x)[:, None] + np.array([0, 1, W + 2, W + 1])
    if split:
        ids = np.full_like(a, -1, dtype=int)
        ids[y, x] = np.arange(len(y))
        for k, (_, _, _, (j, i, corner)) in enumerate(corners(a)):
            nodes[ids[j, i], corner] = (W + 1) * (H + 1) + k
    active, compressed = np.unique(nodes.ravel(), return_inverse=True)
    dofs = (2 * compressed.reshape(nodes.shape)[:, :, None] + np.arange(2)).reshape(-1, 8)
    size = 2 * len(active)
    ke = element(1 / refine)
    E = np.ones(len(nodes))
    if weak is not None:
        E[(x // refine == weak[0]) & (y // refine == weak[1])] = 0.5
        assert np.sum(E == 0.5) == refine * refine
    K = sparse.coo_matrix(
        (
            (E[:, None] * ke.ravel()).ravel(),
            (np.repeat(dofs, 8, axis=1).ravel(), np.tile(dofs, (1, 8)).ravel()),
        ),
        shape=(size, size),
    ).tocsc()

    def dof(nodes, direction):
        loc = np.searchsorted(active, nodes)
        assert np.all(active[loc] == nodes)
        return 2 * loc + direction

    fixed = dof([0, 0, W], [0, 1, 1])
    top = dof(H * (W + 1) + np.arange(W + 1), 1)
    free = np.setdiff1d(np.arange(size), fixed)
    rhs = np.searchsorted(free, top)
    assert np.all(free[rhs] == top)
    sub = K[free, :][:, free].tocsc()
    reac = K[fixed, :][:, free].tocsr()
    lu = splu(sub, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0, options={"SymmetricMode": True})
    pivots = lu.U.diagonal()
    if min(pivots) <= 1e-12 or not np.array_equal(lu.perm_r, lu.perm_c):
        raise ArithmeticError("Singular or non-positive stiffness")
    G = np.empty((W + 1, W + 1))
    residual = balance = 0.0
    if mirror:
        assert np.array_equal(a, a[:, ::-1]) and weak is None and W % 2 == 0
    n_rhs = W // 2 + 1 if mirror else W + 1
    for start in range(0, n_rhs, 12):
        ix = np.arange(start, min(start + 12, n_rhs))
        F = np.zeros((len(free), len(ix)), order="F")
        F[rhs[ix], np.arange(len(ix))] = -1
        U = lu.solve(F)
        G[:, ix] = -U[rhs]
        residual = max(residual, float(np.max(np.abs(sub @ U - F))))
        expected = np.array([np.zeros_like(ix), 1 - ix / W, ix / W])
        balance = max(balance, float(np.max(np.abs(reac @ U - expected))))
    if mirror:
        G[:, W // 2 + 1 :] = G[::-1, W // 2 - 1 :: -1]
    asym = float(np.max(np.abs(G - G.T)))
    idx = G.diagonal().argmax()
    F = np.zeros(len(free))
    F[rhs[idx]] = -1
    displacement = np.zeros(size)
    displacement[free] = lu.solve(F)
    local = displacement[dofs]
    strain_work = E * np.sum((local @ ke) * local, axis=1)
    ediff = abs(strain_work.sum() / G[idx, idx] - 1)
    if residual > 5e-7 or balance > 5e-7 or asym / G.max() > 1e-8 or ediff > 1e-7:
        raise ArithmeticError((residual, balance, asym, ediff))
    stats = {
        "free_dofs": len(free),
        "min_pivot": pivots.min(),
        "residual_max": residual,
        "reaction_error": balance,
        "reciprocity_error_relative": asym / G.max(),
        "work_error_relative": ediff,
        "peak_cell_work_share": strain_work.max() / strain_work.sum(),
    }
    G = (G + G.T) / 2
    if select is not None:
        # Choose one interior original cell from the intact model.
        # Maximal local work at the governing position of the two-unit pad.
        peak = continuous(G, refine, "pad")
        center = peak["continuous_x_peak"]
        P = load_matrix(W // refine, refine, "pad", [center])[0]
        F = np.zeros(len(free))
        F[rhs] = -P
        displacement[free] = lu.solve(F)
        local = displacement[dofs]
        energy = E * np.sum((local @ ke) * local, axis=1)
        H0, W0 = H // refine, W // refine
        bins = np.bincount(
            (y // refine) * W0 + x // refine, weights=energy, minlength=H0 * W0
        ).reshape(H0, W0)
        assert np.isclose(energy.sum(), peak["continuous_peak"], rtol=1e-7)
        bins[-1] = 0
        bins[:2, :2] = 0
        bins[:2, -2:] = 0
        # Resolve ties at the leftmost column, bottommost row.
        j, i = min(zip(*np.nonzero(bins >= bins.max() * (1 - 1e-8))), key=lambda t: (t[1], t[0]))
        select.update(
            x_cell=i + 0.5,
            y_cell=j + 0.5,
            share=bins[j, i] / energy.sum(),
            x_intact=center,
            peak_intact=peak["continuous_peak"],
        )
    return G, stats


def load_matrix(W, f, kind, centers):
    x = np.asarray(centers)[:, None]
    nodes = np.arange(W * f + 1)[None, :] / f
    if kind == "point":
        F = np.maximum(1 - f * np.abs(nodes - x), 0.0)
    else:
        F = np.zeros((len(x), nodes.size))
        offsets = {"pad": [0], "axles": [-6, +6]}[kind]
        for off in offsets:
            left = np.maximum(x + off - 1, nodes[:, :-1])
            right = np.minimum(x + off + 1, nodes[:, 1:])
            area = np.maximum(right - left, 0) / (2 * len(offsets))
            t = ((right + left) / 2 - nodes[:, :-1]) * f
            F[:, :-1] += area * (1 - t)
            F[:, 1:] += area * t
    assert np.min(F) >= -1e-14
    assert np.max(abs(F.sum(axis=1) - 1)) < 1e-13
    assert np.max(abs(F @ nodes.T - x)) < 1e-11
    return F


def moving(G, f, kind):
    W = (len(G) - 1) // f
    margin = {"point": 0, "pad": 1, "axles": 7}[kind]
    x = np.arange(margin, W - margin + 0.1, 0.5)
    F = load_matrix(W, f, kind, x)
    work = np.sum((F @ G) * F, axis=1)
    return x, work


def overview(x, y):
    i = y.argmax()
    return {
        "samples": len(x),
        "mean": y.mean(),
        "p95": np.percentile(y, 95),
        "peak": y[i],
        "x_peak": x[i],
        "midspan": y[len(y) // 2],
        "min": y.min(),
    }


def continuous_mean(G):
    return np.mean((G.diagonal()[:-1] + G.diagonal()[1:] + G.diagonal(1)) / 3)


def continuous(G, f, kind):
    # Since both footprint edges cross nodes simultaneously, load vectors
    # are quadratic on every h-interval; the work is degree at most four.
    if kind == "point":
        peak = G.diagonal().max()
        loc = np.flatnonzero(np.isclose(G.diagonal(), peak, rtol=1e-9, atol=1e-10))[0] / f
        return {
            "continuous_mean": continuous_mean(G),
            "continuous_peak": peak,
            "continuous_x_peak": loc,
        }
    W = (len(G) - 1) // f
    m = {"pad": 1, "axles": 7}[kind]
    xs = np.arange(m * f, (W - m) * f) / f
    a = load_matrix(W, f, kind, xs)
    mid = load_matrix(W, f, kind, xs + 0.5 / f)
    end = load_matrix(W, f, kind, xs + 1 / f)
    b = 4 * mid - 3 * a - end
    c = 2 * (a + end - 2 * mid)
    terms = [a, b, c]
    co = np.zeros((len(xs), 5))
    for i, term in enumerate(terms):
        product = term @ G
        for j, v in enumerate(terms):
            co[:, i + j] += np.sum(product * v, axis=1)
    values = []
    for x, r in zip(xs, co):
        roots = np.roots((r[1:] * np.arange(1, 5))[::-1])
        trials = [0.0, 1.0] + [z.real for z in roots if abs(z.imag) < 1e-8 and 0 < z.real < 1]
        values.extend((x + t / f, np.polynomial.polynomial.polyval(t, r)) for t in trials)
    peak = max(y for x, y in values)
    loc = min(x for x, y in values if abs(y - peak) < 1e-9 * max(1, peak))
    mean = np.mean(co @ (1 / np.arange(1, 6)))
    return {"continuous_mean": mean, "continuous_peak": peak, "continuous_x_peak": loc}


def save(file, rows, update=()):
    if update and (OUT / file).exists():
        with (OUT / file).open("r", newline="", encoding="utf-8") as src:
            prior = [r for r in csv.DictReader(src) if r["layout"] not in update]
        rows = prior + rows
    if not rows:
        return
    with (OUT / file).open("w", newline="", encoding="utf-8") as out:
        w = csv.DictWriter(out, list(dict.fromkeys(key for row in rows for key in row)))
        w.writeheader()
        w.writerows(rows)


def run(names, merge=False):
    summaries = []
    allpos = []
    checks = []
    topology = []
    hazards = []
    damage = []
    for name in names:
        raw = np.loadtxt(OUT.parent / "layouts" / (name + ".csv"), delimiter=",")
        assert raw.shape == (24, 144) and np.isin(raw, (0, 1)).all()
        a = raw[::-1].astype(bool)
        d, contacts, cut = diagnose(a)
        topology.append(dict(layout=name, **d))
        print(name, d, flush=True)
        for x, y, *_ in contacts:
            hazards.append(dict(layout=name, issue="corner", x=x, y=y))
        for j, i in sorted(cut):
            hazards.append(dict(layout=name, issue="cut_cell_center", x=i + 0.5, y=j + 0.5))
        for i in np.where(~a[-1])[0]:
            hazards.append(dict(layout=name, issue="missing_edge", x=i + 0.5, y=len(a)))
        for split in (False, True):
            for f in (1, 2):
                key = {"layout": name, "contact": "split" if split else "shared", "refine": f}
                if not d["supports_present"] or d["missing_top_edges"]:
                    checks.append(dict(**key, status="support_or_deck_gap"))
                    continue
                if (split and d["edge_components"] != 1) or (not split and d["rigid_modes_shared"]):
                    checks.append(dict(**key, status="rigid_motion"))
                    continue
                if split and not contacts:
                    # Exact equality of both stiffness models.
                    continue
                select = {} if (split or not contacts) else None
                try:
                    G, stats = flexibility(a, f, split, select=select)
                except (RuntimeError, ArithmeticError) as err:
                    checks.append(dict(**key, status=str(err)))
                    continue
                checks.append(dict(**key, status="ok", **stats))
                if select:
                    weakened, trial_stats = flexibility(
                        a, f, split, weak=(int(select["x_cell"]), int(select["y_cell"]))
                    )
                    failed = continuous(weakened, f, "pad")
                    assert failed["continuous_peak"] >= select["peak_intact"] - 1e-8
                    damage.append(
                        dict(
                            **key,
                            **select,
                            x_weak=failed["continuous_x_peak"],
                            peak_weak=failed["continuous_peak"],
                            factor=failed["continuous_peak"] / select["peak_intact"],
                            reaction_error=trial_stats["reaction_error"],
                        )
                    )
                for kind in ("point", "pad", "axles"):
                    x, y = moving(G, f, kind)
                    exact = continuous(G, f, kind)
                    assert exact["continuous_peak"] >= y.max() - 1e-8
                    rows = (
                        [("integers", x[::2], y[::2]), ("half_step", x, y)]
                        if kind == "point"
                        else [("half_step", x, y)]
                    )
                    for sampling, X, Y in rows:
                        record = dict(**key, load=kind, sampling=sampling, **overview(X, Y))
                        record.update(exact)
                        summaries.append(record)
                        print(
                            name,
                            key["contact"],
                            f,
                            kind,
                            sampling,
                            "peak %.6f @ %.1f mean %.6f"
                            % (record["peak"], record["x_peak"], record["mean"]),
                            flush=True,
                        )
                    for X, Y in zip(x, y):
                        allpos.append(dict(**key, load=kind, x=X, compliance=Y))
    update = names if merge else ()
    save("weakening.csv", damage, update)
    save("summary.csv", summaries, update)
    save("topology.csv", topology, update)
    save("positions.csv", allpos, update)
    save("checks.csv", checks, update)
    if hazards or merge:
        save("details.csv", hazards, update)
    else:
        (OUT / "details.csv").write_text("layout,issue,x,y\n")


def tests():
    K = element(1)
    np.testing.assert_allclose(K, element(0.5), atol=2e-15)
    np.testing.assert_allclose(np.linalg.eigvalsh(K)[:3], 0, atol=1e-14)
    u = np.array([0, 0, 1, 0, 1, -0.3, 0, -0.3])
    assert abs(u @ K @ u - 1) < 1e-14
    assert diagnose(np.eye(2, dtype=bool))[0]["corners"] == 1
    hinge = np.array([[1, 0, 1], [0, 1, 1]], bool)
    assert diagnose(hinge)[0]["rigid_modes_shared"] == 1
    assert diagnose(np.array([[1, 0, 1], [1, 0, 1]], bool))[0]["rigid_modes_shared"] == 3
    bar = np.ones((1, 12), bool)
    assert len(cut_cells(bar)[0]) == 10
    for point in [True, False]:
        a = np.ones((6, 18), bool)
        if point:
            a[2, 7] = a[3, 8] = False
        for f in (1, 2):
            g, stats = flexibility(a, f, False)
            select = {}
            s, _ = flexibility(a, f, True, select=select)
            broken, _ = flexibility(a, f, True, weak=(int(select["x_cell"]), int(select["y_cell"])))
            peak = continuous(broken, f, "pad")
            assert peak["continuous_peak"] >= select["peak_intact"] * (
                1 + 0.5 * select["share"] - 1e-8
            )
            if point:
                assert np.min(s.diagonal() - g.diagonal()) > -1e-9
                assert s.max() > g.max() + 1e-5
            else:
                np.testing.assert_allclose(g, g[::-1, ::-1], atol=2e-9)
                np.testing.assert_allclose(g, s, atol=1e-12)
                fast, _ = flexibility(a, f, False, mirror=True)
                np.testing.assert_allclose(g, fast, atol=1e-10)
            for kind in ["point", "pad", "axles"]:
                x, y = moving(g, f, kind)
                exact = continuous(g, f, kind)
                pts = np.linspace(x.min(), x.max(), 2 * f * int(np.ptp(x)) + 1)
                F = load_matrix(18, f, kind, pts)
                weights = np.array([5 / 18, 4 / 9, 5 / 18])
                gauss = (1 + np.array([-1, 0, 1]) * np.sqrt(0.6)) / (2 * f)
                Fq = load_matrix(18, f, kind, (pts[:-1:2, None] + gauss).ravel())
                work = np.sum((Fq @ g) * Fq, axis=1)
                assert (
                    abs((work.reshape(-1, 3) @ weights).mean() - exact["continuous_mean"]) < 1e-10
                )
                assert exact["continuous_peak"] >= np.sum((F @ g) * F, axis=1).max() - 1e-10
                if f == 2:
                    assert np.min(y - moving(old, 1, kind)[1]) >= -1e-8
            if f == 1:
                old = g
    print("Q4, support, hinge, cut, reciprocity, mirror, refinement and load checks passed.")


if __name__ == "__main__":
    if hasattr(os, "nice"):
        os.nice(10)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.add_argument(
        "--merge", action="store_true", help="replace named layouts and retain all other records"
    )
    parser.add_argument(
        "names",
        nargs="*",
        default=["center", "mean", "power", "guarded", "repair", "firm", "balanced"],
    )
    opts = parser.parse_args()
    if opts.test:
        tests()
    else:
        run(opts.names, opts.merge)
