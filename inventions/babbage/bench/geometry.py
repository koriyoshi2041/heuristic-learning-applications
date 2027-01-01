"""Cam/radial roller kinematics in mm. Complex coordinates, +Y upwards.
The shaft angle phi is CCW, hence a body-frame pitch point has polar angle -phi.
"""

import os

for key in ("VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np

TAU = 2 * np.pi
RHO = 3.0


def pitch(phi, R, V, A):
    radial = np.exp(-1j * phi)
    speed = np.hypot(R, V)
    center = R * radial
    outward = (R + 1j * V) * radial / speed
    contact = center - RHO * outward
    kappa = (R**2 + 2 * V**2 - R * A) / speed**3
    jac = 1 - RHO * kappa
    if np.any(jac <= 0):
        raise ValueError("offset cusp or local undercut in pitch curve")
    if np.any(R**2 - RHO * speed <= 0):
        raise ValueError("profile fails polar monotonicity")
    return center, contact, np.rad2deg(np.arctan2(V, R)), kappa, kappa / jac


def sample(R, V, A, factor, angles=None):
    # Quintic Hermite reference through every position, slope and acceleration,
    # with periodic seam between the last and first rows.
    n = len(R)
    step = TAU / n
    if angles is None:
        phi = np.arange(n * factor) * TAU / (n * factor)
        j = np.arange(n * factor) // factor
        u = (np.arange(n * factor) % factor) / factor
    else:
        phi = np.mod(angles, TAU)
        j0 = np.floor(phi / step).astype(int)
        u = phi / step - j0
        j = j0 % n
    a, b, c = R, step * V, 0.5 * step**2 * A
    dr = np.roll(a, -1) - a - b - c
    dv = np.roll(b, -1) - b - 2 * c
    da = np.roll(c, -1) - c
    d, e, f = 10 * dr - 4 * dv + da, -15 * dr + 7 * dv - 2 * da, 6 * dr - 3 * dv + da
    r = a[j] + u * (b[j] + u * (c[j] + u * (d[j] + u * (e[j] + u * f[j]))))
    v = (b[j] + u * (2 * c[j] + u * (3 * d[j] + u * (4 * e[j] + u * 5 * f[j])))) / step
    acc = (2 * c[j] + u * (6 * d[j] + u * (12 * e[j] + u * 20 * f[j]))) / step**2
    return phi, r, v, acc


def recover(poly, phi, rho=RHO):
    """Outer intersection of +x and the convex capsules of ALL polygon edges.
    Angular culling is geometric. No estimate of the contact index from derivatives.
    The return values are radius, dR/dphi and signed pressure angle in degrees.
    """
    n = len(poly)
    step = TAU / n
    edge = np.roll(poly, -1) - poly
    span = -np.angle(np.roll(poly, -1) / poly)
    if not (span.min() > 0 and span.max() < np.pi and abs(span.sum() - TAU) < 1e-7):
        raise ValueError("Expected a simple clockwise single-turn polar polygon.")
    # Every point of each segment has radius >= smallest endpoint radius
    # times cos(half angular span), by projection onto its angular bisector.
    floor = abs(poly).min() * np.cos(0.5 * span.max())
    if not floor > 2 * rho:
        raise ValueError("Need positive radial clearance")
    # A positive-x support farther than rho requires a contact point with x>0
    # and |y|<=rho. Bound the edge-start index by its angular deviation.
    deviation = abs(np.angle(poly * np.exp(1j * step * np.arange(n)))).max()
    half = int(np.ceil((np.arcsin(rho / floor) + span.max() + deviation) / step)) + 1
    idx = np.floor(phi / step).astype(int)
    spin = np.exp(1j * phi)
    hi = np.zeros(len(phi))
    slope = np.zeros_like(hi)
    norm = 1j * edge / abs(edge)
    for shift in range(-half, half + 1):
        i = (idx + shift) % n
        z = poly[i] * spin
        # End disk of each capsule. Each polygon vertex is visited once per window.
        root = np.sqrt(np.maximum(rho * rho - z.imag**2, 0.0))
        candidate = z.real + root
        take = (root > 0) & (candidate > hi)
        hi[take] = candidate[take]
        slope[take] = -z.imag[take] / root[take]
        # Offset edge of each capsule. Segment angles increase clockwise,
        # so at the +x crossing the outward normal has nx>0.
        normal = norm[i] * spin
        seg = edge[i] * spin
        t = -(z.imag + rho * normal.imag) / np.where(seg.imag == 0, 1.0, seg.imag)
        candidate = z.real + t * seg.real + rho * normal.real
        take = (normal.real > 0) & (t >= 0) & (t <= 1) & (candidate > hi)
        hi[take] = candidate[take]
        slope[take] = normal.imag[take] / normal.real[take]
    assert np.isfinite(hi).all() and np.isfinite(slope).all() and hi.min() > rho
    # Normal projection of the velocity of the contact point on the turning cam.
    return hi, hi * slope, np.rad2deg(np.arctan(slope))


def all_pairs(poly, phi, rho=RHO):
    # Separate regression reference with no candidate filtering, solving the
    # slope-stationary point of x + sqrt(rho^2-y^2) on every segment.
    a = poly[None, :] * np.exp(1j * phi[:, None])
    b = np.roll(a, -1, axis=1)
    delta = b - a
    slope = delta.real / np.where(delta.imag == 0, 1.0, delta.imag)
    yy = rho * slope / np.hypot(1.0, slope)
    t = np.clip((yy - a.imag) / np.where(delta.imag == 0, 1.0, delta.imag), 0, 1)
    t = np.where(delta.imag == 0, (delta.real >= 0).astype(float), t)
    z = a + t * delta
    rad = rho * rho - z.imag**2
    return np.where(rad >= 0, z.real + np.sqrt(np.maximum(0.0, rad)), -np.inf).max(1)


def controls():
    # The circle of roller centres is displaced from the shaft axis.
    phi = np.arange(900) * TAU / 900
    for center in (0j, 2 + 1j):
        z = center * np.exp(1j * phi)
        a, b = z.real, z.imag
        s = np.sqrt(85**2 - b * b)
        R = a + s
        V = -b - a * b / s
        A = -a - (a * a - b * b) / s - a * a * b * b / s**3
        C, P, pressure, k, t = pitch(phi, R, V, A)
        assert abs(abs(P - center) - 82).max() < 1e-10
        assert abs(k - 1 / 85).max() < 1e-11 and abs(t - 1 / 82).max() < 1e-11
        r, v, alpha = recover(P, phi)
        assert abs(r - R).max() < 1e-10 and abs(v - V).max() < 1e-8
        assert abs(alpha - pressure).max() < 1e-8
    # Oscillating point radii, an independent full-edge check between vertices.
    P *= 1 + 0.0004 * np.cos(np.arange(len(phi)) * 1.05)
    x = phi[::9] + 0.00031
    y = recover(P, x)[0]
    assert abs(y - all_pairs(P, x)).max() < 1e-9


if __name__ == "__main__":
    controls()
    print("Concentric and eccentric circles plus independent segment search passed.")
