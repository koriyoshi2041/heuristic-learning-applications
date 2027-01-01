"""C1 cubic fabrication profile and independent reconstruction of its roller curve."""

from geometry import np, pitch, sample, TAU, RHO, recover
from pathlib import Path
import json, csv, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
BORES = [(0.0, 0.0, 6.0), (20.0, 0.0, 1.5)]
SEGMENTS = 1800


def bezier(phi, r, v, a, n):
    _, z, _, k, _ = pitch(phi, r, v, a)
    assert len(phi) % n == 0
    speed = (1 - RHO * k) * (v - 1j * r) * np.exp(-1j * phi)
    # Quantize the point and the tangent separately. Opposite handles are
    # exact mirrors of each other in serialized decimal CAD coordinates.
    integer = lambda u: np.rint(np.column_stack([u.real, u.imag]) * 1e9).astype(np.int64)
    stride = len(z) // n
    p = integer(z[::stride])
    handle = integer(speed[::stride] * (TAU / n / 3))
    path = np.stack([p, p + handle, np.roll(p - handle, -1, axis=0)], axis=1).reshape(-1, 2)
    return np.vstack([path, p[0]]) / 1e9


def export(points):
    pts = [(f"{u:.9f}", f"{v:.9f}") for u, v in points]
    n = (len(points) - 1) // 3
    d = "M " + " ".join(pts[0]) + " C " + " ".join(x + " " + y for x, y in pts[1:]) + " Z"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="200mm" height="200mm" viewBox="0 0 200 200">',
        "<title>Cam, 1:1 mm, CCW drive. Cubic profile, 12 mm bore, 3 mm index.</title>",
        '<g fill="none" stroke="#152738" stroke-width="0.075" transform="translate(100 100) scale(1 -1)">',
        f'<path d="{d}"/>',
    ]
    svg.extend(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in BORES)
    svg.append("</g></svg>")
    (ROOT / "cam.svg").write_text("\n".join(svg) + "\n")
    # Piecewise cubic Bernstein segments as a single non-rational B-spline.
    # Triple internal knots, clamped ends, coincident endpoints and matched derivatives.
    knots = [0] * 4 + [i for i in range(1, n) for _ in range(3)] + [n] * 4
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
        (0, "SPLINE"),
        (5, 10),
        (100, "AcDbEntity"),
        (8, 0),
        (100, "AcDbSpline"),
        (210, 0.0),
        (220, 0.0),
        (230, 1.0),
        (70, 9),
        (71, 3),
        (72, len(knots)),
        (73, len(pts)),
        (74, 0),
        (42, 1e-10),
        (43, 1e-10),
    ]
    pairs.extend((40, f"{t}.0") for t in knots)
    for x, y in pts:
        pairs.extend([(10, x), (20, y), (30, 0.0)])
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
    (ROOT / "cam.dxf").write_bytes("".join(f"{g:>3}\r\n{v}\r\n" for g, v in pairs).encode("ascii"))


def read_cubic():
    svg = ET.parse(ROOT / "cam.svg").getroot()
    assert (
        svg.attrib["width"] == svg.attrib["height"] == "200mm"
        and svg.attrib["viewBox"] == "0 0 200 200"
    )
    group = svg.find("{*}g")
    assert group.attrib["transform"] == "translate(100 100) scale(1 -1)"
    path = group.find("{*}path").attrib["d"]
    assert path.startswith("M ") and path.endswith(" Z") and path.count(" C ") == 1
    m = np.fromstring(path[2:-2].replace(" C ", " "), sep=" ").reshape(-1, 2)
    assert [
        tuple(float(c.attrib[k]) for k in ("cx", "cy", "r")) for c in group.findall("{*}circle")
    ] == BORES
    raw = (ROOT / "cam.dxf").read_text().splitlines()
    pairs = list(zip(map(int, raw[::2]), raw[1::2], strict=True))
    assert pairs[pairs.index((9, "$INSUNITS")) + 1] == (70, "4")
    start = pairs.index((0, "SPLINE"))
    end = pairs.index((0, "CIRCLE"))
    header = pairs[start:end]
    assert all(
        t in header for t in [(70, "9"), (71, "3"), (72, str(len(m) + 4)), (73, str(len(m)))]
    )
    knots = [float(v) for k, v in header if k == 40]
    assert knots == [0] * 4 + [i for i in range(1, SEGMENTS) for _ in range(3)] + [SEGMENTS] * 4
    coords = [float(v) for k, v in header if k in (10, 20, 30)]
    points = np.array(coords).reshape(-1, 3)
    assert np.all(points[:, 2] == 0) and np.array_equal(m, points[:, :2])
    assert [float(v) for k, v in pairs[end:] if k in (10, 20, 40)] == [
        v for row in BORES for v in row
    ]
    assert np.array_equal(m[0], m[-1])
    fixed = np.rint(m * 1e9).astype(np.int64)
    assert np.array_equal(fixed[1::3] - fixed[:-1:3], np.roll(fixed[3::3] - fixed[2::3], 1, axis=0))
    z = m[:, 0] + 1j * m[:, 1]
    controls = z[3 * np.arange(SEGMENTS)[:, None] + np.arange(4)]
    # Evaluate the serialized DXF knot vector using an independent B-spline implementation.
    from scipy.interpolate import BSpline

    spline = BSpline(knots, points[:, :2], 3)
    for t in (0.173, 0.521, 0.806):
        val = spline(np.arange(SEGMENTS) + t)
        u = 1 - t
        weights = np.array([u**3, 3 * t * u**2, 3 * t * t * u, t**3])
        assert abs(val[:, 0] + 1j * val[:, 1] - (controls * weights).sum(1)).max() < 1e-10
    return controls


def regular(b):
    d = 3 * np.diff(b, axis=1)
    dd = 2 * np.diff(d, axis=1)
    unit = d[:, 1] / abs(d[:, 1])
    min_v = (unit.conj()[:, None] * d).real.min(1)
    # All Bernstein weights are nonnegative, sum to 1.
    max_k = (abs(dd).max(1) / min_v**2).max()
    cross = (b[:, :, None].conj() * d[:, None, :]).imag.max()
    assert min_v.min() > 0 and cross < 0 and max_k * RHO < 1
    return dict(curvature_abs_bound=max_k, max_cross_product=cross, min_speed=min_v.min())


def invert(b, phi):
    # Solve arg(C(t)+rho*n(t)) + phi = 0 using only exported control points.
    u = phi * (len(b) / TAU)
    for _ in range(5):
        i = np.floor(u).astype(int)
        t = u - i
        s = 1 - t
        a, d, e, f = b[i % len(b)].T
        h, j, l = d - a, e - d, f - e
        c = a * s**3 + 3 * s * t * (s * d + t * e) + f * t**3
        v = 3 * (s * s * h + 2 * s * t * j + t * t * l)
        acc = 6 * (s * (j - h) + t * (l - j))
        k = -(v.conj() * acc).imag / abs(v) ** 3
        normal = 1j * v / abs(v)
        q = c + RHO * normal
        error = np.angle(q * np.exp(1j * phi))
        deriv = (q.conj() * v).imag * (1 + RHO * k) / abs(q) ** 2
        assert deriv.max() < 0
        u -= error / deriv
    assert abs(error).max() < 1e-11
    n = normal * np.exp(1j * phi)
    assert n.real.min() > 0
    return abs(q), abs(q) * n.imag / n.real, np.degrees(np.angle(n)), k


def main_torque(r, v):
    return 2 * (60 + 4 * (r - 85)) * v / 1000


def certify(R, V, A, poly=None):
    phi = TAU * np.arange(len(R)) / len(R)
    export(bezier(phi, R, V, A, SEGMENTS))
    b = read_cubic()
    report = regular(b)
    phi, r0, v0, a0 = sample(R, V, A, 4)
    r, v, p, k = invert(b, phi)
    dm = main_torque(r, v) - main_torque(r0, v0)
    report.update(
        segments=SEGMENTS,
        steps=len(r),
        max_pressure_deg=abs(p).max(),
        R_peak_mm=abs(r - r0).max(),
        slope_peak_mm_rad=abs(v - v0).max(),
        torque_error_peak_Nm=abs(dm).max(),
        torque_error_rms_Nm=np.sqrt(np.mean(dm * dm)),
        min_convex_radius_mm=1 / k.max(),
        min_concave_radius_mm=-1 / k.min(),
    )
    assert report["torque_error_peak_Nm"] < 0.001
    print(json.dumps(report, indent=2), flush=True)
    return report


if __name__ == "__main__":
    data = np.genfromtxt(ROOT.parent / "design.csv", names=True, delimiter=",")
    certify(*[data[k] for k in ["R_mm", "dr_dphi", "d2r_dphi2"]])
