"""Independent fabrication geometry audit. Input: ../design.csv. Outputs stay in bench/."""

from geometry import TAU, RHO, pitch, sample, recover, all_pairs, controls, np
from pathlib import Path
import csv, json, hashlib, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "design.csv"
BORES = [(0.0, 0.0, 6.0), (20.0, 0.0, 1.5)]
PRECISION = 7


def torque(r, v):
    return 2 * (60 + 4 * (r - 85)) * v / 1000


def cad(poly):
    assert abs(poly).max() < 100 and abs(poly).min() > 22
    pts = [(f"{z.real:.{PRECISION}f}", f"{z.imag:.{PRECISION}f}") for z in poly]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="200mm" height="200mm" viewBox="0 0 200 200">',
        "<title>Roller cam, 1:1 mm, CCW drive, 12 mm bore and 3 mm locating hole</title>",
        '<g fill="none" stroke="#152738" stroke-width="0.075" transform="translate(100 100) scale(1 -1)">',
        '<polygon points="' + " ".join(x + "," + y for x, y in pts) + '"/>',
    ]
    svg.extend(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in BORES)
    svg.append("</g></svg>")
    (ROOT / "cam-chord.svg").write_text("\n".join(svg) + "\n")
    pairs = [
        (0, "SECTION"),
        (2, "HEADER"),
        (9, "$ACADVER"),
        (1, "AC1015"),
        (9, "$INSUNITS"),
        (70, 4),
        (9, "$MEASUREMENT"),
        (70, 1),
        (0, "ENDSEC"),
        (0, "SECTION"),
        (2, "ENTITIES"),
        (0, "LWPOLYLINE"),
        (5, 10),
        (100, "AcDbEntity"),
        (8, 0),
        (100, "AcDbPolyline"),
        (90, len(pts)),
        (70, 1),
    ]
    for x, y in pts:
        pairs.extend([(10, x), (20, y)])
    for j, (x, y, r) in enumerate(BORES):
        pairs.extend(
            [
                (0, "CIRCLE"),
                (5, 11 + j),
                (100, "AcDbEntity"),
                (8, 0),
                (100, "AcDbCircle"),
                (10, x),
                (20, y),
                (30, 0.0),
                (40, r),
            ]
        )
    pairs.extend([(0, "ENDSEC"), (0, "EOF")])
    (ROOT / "cam-chord.dxf").write_bytes(
        "".join(f"{k:>3}\r\n{v}\r\n" for k, v in pairs).encode("ascii")
    )


def readback():
    svg = ET.parse(ROOT / "cam-chord.svg").getroot()
    assert svg.attrib["width"] == svg.attrib["height"] == "200mm"
    assert svg.attrib["viewBox"] == "0 0 200 200"
    group = svg.find("{*}g")
    assert group.attrib["transform"] == "translate(100 100) scale(1 -1)"
    shape = group.find("{*}polygon").attrib["points"]
    pts = np.array([complex(*map(float, s.split(","))) for s in shape.split()])
    assert [
        tuple(float(c.attrib[k]) for k in ("cx", "cy", "r")) for c in group.findall("{*}circle")
    ] == BORES
    raw = (ROOT / "cam-chord.dxf").read_text().splitlines()
    pairs = list(zip(map(int, raw[::2]), raw[1::2], strict=True))
    assert pairs[pairs.index((9, "$INSUNITS")) + 1] == (70, "4")
    start = pairs.index((0, "LWPOLYLINE"))
    stop = pairs.index((0, "CIRCLE"))
    line = pairs[start:stop]
    assert (70, "1") in line and (90, str(len(pts))) in line
    xy = [(k, float(v)) for k, v in line if k in (10, 20)]
    assert all(k == (20 if i % 2 else 10) for i, (k, v) in enumerate(xy))
    dxf = np.array([complex(v, w) for (_, v), (_, w) in zip(xy[::2], xy[1::2], strict=True)])
    assert np.array_equal(pts, dxf)
    values = [float(v) for k, v in pairs[stop:] if k in (10, 20, 40)]
    assert values == [x for hole in BORES for x in hole]
    return dxf


def cover(R, V, A):
    # Quintic Bernstein representation bounds the pitch data and derivatives.
    h = TAU / len(R)
    shift = lambda x: np.roll(x, -1)
    b = np.column_stack(
        [
            R,
            R + h * V / 5,
            R + 2 * h * V / 5 + h * h * A / 20,
            shift(R - 2 * h * V / 5 + h * h * A / 20),
            shift(R - h * V / 5),
            shift(R),
        ]
    )
    lower = b.min() - 0.00001
    upper = b.max() + 0.00001
    v = abs(np.diff(b, axis=1)).max() * 5 / h + 0.0001
    acc = abs(np.diff(b, n=2, axis=1)).max() * 20 / h**2 + 0.1
    k = (upper**2 + 2 * v**2 + upper * acc) / lower**3
    # Sign of the derivative of squared point-to-profile distance on |delta|<=pi/2.
    margin = lower**2 * 2 / np.pi - v * (v + upper * np.pi / 4)
    assert 1 - RHO * k > 0 and margin > 0 and lower > 2 * RHO
    return dict(
        pitch_low_mm=lower,
        pitch_high_mm=upper,
        slope_abs=v,
        acceleration_abs=acc,
        curvature_abs=k,
        contact_margin_mm2=margin,
    )


def benchmark(label, z, nominal, ref, step=0):
    phi, R, V, alpha, M, A = ref
    y, v, p = recover(z, phi)
    delta = y - R
    dm = torque(y, v) - M
    rms = lambda a: float(np.sqrt(np.mean(a * a)))

    # Refine likely peaks where the contacting edge or vertex changes.
    # Retain grid RMS to weight all azimuths equally.
    def pick(q, signals):
        indices = []
        for g in signals:
            peaks = np.flatnonzero((g >= np.roll(g, -1)) & (g >= np.roll(g, 1)))
            indices.extend(peaks[np.argsort(g[peaks])[-40:]])
        return q[np.unique(indices)]

    signals = abs(np.stack([dm, delta, v - V, p, p - alpha]))
    maxima = signals.max(1)
    idx = signals[0].argmax()
    theta, sign = phi[idx], dm[idx]
    points = pick(phi, signals)
    # Add seam candidates: external offsets of each endpoint, and both sides
    # of the external offset-line intersection between adjacent edges.
    edges = np.roll(z, -1) - z
    normal = 1j * edges / abs(edges)
    previous = np.roll(normal, 1)
    corner = z + RHO * (normal + previous) / (1 + (normal * np.conj(previous)).real)
    convex = (normal * np.conj(previous)).imag <= 0
    end1 = -np.angle(z + RHO * normal)
    end2 = -np.angle(z + RHO * previous)
    candidate = np.r_[
        np.where(convex, end1, -np.angle(corner) - 1e-10),
        np.where(convex, end2, -np.angle(corner) + 1e-10),
    ]
    q, r0, v0, _ = sample(R[::2], V[::2], A, 1, candidate)
    r1, v1, p1 = recover(z, q)
    net = torque(r1, v1) - torque(r0, v0)
    seam = abs(np.stack([net, r1 - r0, v1 - v0, p1, p1 - np.degrees(np.arctan2(v0, r0))]))
    if seam[0].max() > maxima[0]:
        j = seam[0].argmax()
        theta, sign = q[j], net[j]
    maxima = np.maximum(maxima, seam.max(1))
    window = TAU / len(phi)
    for iteration in range(4):
        q = points[:, None] + np.linspace(-window, window, 17)
        q, r0, v0, _ = sample(R[::2], V[::2], A, 1, q.ravel())
        r1, v1, p1 = recover(z, q)
        net = torque(r1, v1) - torque(r0, v0)
        xx = abs(np.stack([net, r1 - r0, v1 - v0, p1, p1 - np.degrees(np.arctan2(v0, r0))]))
        if xx[0].max() > maxima[0]:
            m = xx[0].argmax()
            theta, sign = q[m], net[m]
        maxima = np.maximum(maxima, xx.max(1))
        if iteration < 3:
            local = xx.reshape(5, -1, 17)
            ranks = np.argsort(local.max(2), axis=1)[:, -28:]
            ids = ranks * 17 + np.take_along_axis(local.argmax(2), ranks, axis=1)
            points = q[np.unique(ids)]
            window /= 8
    m_peak, r_peak, v_peak, p_peak, pe_peak = maxima
    return dict(
        case=label,
        n=len(z),
        step_mm=step,
        vertex_peak_mm=abs(z - nominal).max(),
        R_peak_mm=r_peak,
        R_rms_mm=rms(delta),
        slope_peak_mm_rad=v_peak,
        slope_rms_mm_rad=rms(v - V),
        pressure_peak_deg=p_peak,
        pressure_error_deg=pe_peak,
        torque_error_peak_Nm=m_peak,
        torque_error_rms_Nm=rms(dm),
        peak_theta_deg=np.degrees(theta) / 2,
        peak_signed_error_Nm=sign,
        torque_coarse_peak_Nm=abs(dm).max(),
    )


def main():
    controls()
    raw = np.genfromtxt(DATA, delimiter=",", names=True)
    assert len(raw) == 18000 and np.isfinite(raw.view(float)).all()
    assert abs(raw["theta_deg"] - np.arange(len(raw)) * 0.01).max() < 1e-9
    assert abs(raw["phi_deg"] - 2 * raw["theta_deg"]).max() < 1e-9
    R, V, A = [raw[k] for k in ["R_mm", "dr_dphi", "d2r_dphi2"]]
    bound = cover(R, V, A)
    phi, r, v, a = sample(R, V, A, 2)
    center, point, angle, k, profile_k = pitch(phi, r, v, a)
    z = point[::2]
    m = torque(r, v)
    ref = phi, r, v, angle, m, A
    for col, values in [("pressure_deg", abs(angle)), ("curvature_mm_inv", k), ("torque_Nm", m)]:
        if col in raw.dtype.names:
            assert abs(raw[col] - values[::2]).max() < 1.0e-8
    assert abs(abs(center - point) - RHO).max() < 1.0e-10
    cad(z)
    filepoints = readback()
    assert abs(z - filepoints).max() < 1e-7
    # Spot-check a completely different reverse search over all polygon segments.
    test = phi[::563] + 0.000054
    discrepancy = abs(recover(filepoints, test)[0] - all_pairs(filepoints, test)).max()
    assert discrepancy < 1.0e-9
    summary = dict(
        input_sha256=hashlib.sha256(DATA.read_bytes()).hexdigest(),
        input_points=len(R),
        checks_per_turn=len(r),
        roller_radius_mm=RHO,
        R_min_mm=r.min(),
        R_max_mm=r.max(),
        outer_radius_min_mm=abs(point).min(),
        outer_radius_max_mm=abs(point).max(),
        max_abs_pressure_deg=abs(angle).max(),
        pressure_peak_theta_deg=np.degrees(phi[abs(angle).argmax()]) / 2,
        pitch_k_min=k.min(),
        pitch_k_max=k.max(),
        min_offset_factor=(1 - RHO * k).min(),
        profile_k_min=profile_k.min(),
        profile_k_max=profile_k.max(),
        min_convex_radius_mm=1 / profile_k.max(),
        min_concave_radius_mm=-1 / profile_k.min(),
        max_abs_body_angle_shift_deg=abs(np.degrees(np.angle(point / center))).max(),
        contact_bound=bound,
        independent_search_difference_mm=discrepancy,
    )
    print(json.dumps(summary, indent=2), flush=True)
    rows = []

    def run(*args):
        rec = benchmark(*args)
        rows.append(rec)
        print(
            rec["case"],
            rec["n"],
            rec["step_mm"],
            *[
                "%.6g" % rec[k]
                for k in (
                    "R_peak_mm",
                    "slope_peak_mm_rad",
                    "pressure_peak_deg",
                    "torque_error_peak_Nm",
                )
            ],
            flush=True,
        )

    run("drawing_chord", filepoints, z, ref)
    for n in (180, 360, 720, 1800, 3600, 9000, 18000):
        poly = z[:: len(z) // n]
        run("chord", poly, poly, ref)
    for n in (720, 1800, 18000):
        poly = z[:: len(z) // n]
        for step in (0.005, 0.01, 0.02, 0.05):
            rounded = poly / abs(poly) * (np.round(abs(poly) / step) * step)
            run("radial_grid", rounded, poly, ref, step)
    for harmonic in (0, 2, 12, 48):
        err = 0.02 * np.cos(harmonic * np.angle(z))
        run(f"radial_mode_{harmonic}", z + z / abs(z) * err, z, ref, 0.02)
    run("shaft_offset_x", z + 0.02, z, ref, 0.02)
    with open(ROOT / "checks.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    summary["drawing_chord"] = rows[0]
    from smooth import certify

    summary["smooth"] = certify(R, V, A, z)
    (ROOT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    data = np.column_stack(
        [raw["theta_deg"], raw["phi_deg"], z.real, z.imag, angle[::2], k[::2], profile_k[::2]]
    )
    np.savetxt(
        ROOT / "profile.csv",
        data,
        fmt=["%.2f", "%.2f", "%.7f", "%.7f", "%.8f", "%.10g", "%.10g"],
        header="theta_deg,phi_deg,x_mm,y_mm,signed_pressure_deg,pitch_curvature_mm_inv,cam_curvature_mm_inv",
        comments="",
        delimiter=",",
    )


if __name__ == "__main__":
    main()
