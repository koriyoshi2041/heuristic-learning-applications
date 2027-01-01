"""Optional connection of CAD playback to the parent's frozen load envelope."""

from geometry import np, TAU, RHO, recover, sample
from smooth import ROOT, read_cubic, invert, main_torque
from verify import readback
import csv, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT.parent))
from assist import envelope


def main():
    raw = np.genfromtxt(ROOT.parent / "design.csv", delimiter=",", names=True)
    R, V, A = [raw[k] for k in ("R_mm", "dr_dphi", "d2r_dphi2")]
    b = read_cubic()
    z = readback()
    edges = np.roll(z, -1) - z
    normals = 1j * edges / abs(edges)
    prior = np.roll(normals, 1)
    corner = z + RHO * (normals + prior) / (1 + (normals * prior.conj()).real)
    convex = (normals * prior.conj()).imag <= 0
    # Joint transitions supplement the uniform parent sample.
    phi = (
        np.r_[
            np.arange(72000) * TAU / 72000,
            np.where(convex, -np.angle(z + RHO * normals), -np.angle(corner) - 1.0e-10),
            np.where(convex, -np.angle(z + RHO * prior), -np.angle(corner) + 1.0e-10),
        ]
        % TAU
    )
    theta = np.degrees(phi) / 2
    l, h = np.concatenate([np.array(envelope(t)) for t in np.array_split(theta, 36)], axis=1)
    _, r, v, _ = sample(R, V, A, 1, phi)
    original = main_torque(r, v)
    rows = []
    for label, torque in [
        ("ideal", original),
        ("cubic", main_torque(*invert(b, phi)[:2])),
        ("chord", main_torque(*recover(z, phi)[:2])),
    ]:
        low = l + torque - 0.03 * abs(torque)
        high = h + torque + 0.03 * abs(torque)
        row = dict(
            case=label,
            positions=len(low),
            floor_Nm=low.min(),
            floor_theta_deg=theta[low.argmin()],
            peak_Nm=high.max(),
            peak_theta_deg=theta[high.argmax()],
            margin_vs_0135_Nm=low.min() - 0.135,
            peak_abs_delta_Nm=abs(torque - original).max(),
        )
        print(row)
        rows.append(row)
    with open(ROOT / "guard.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
