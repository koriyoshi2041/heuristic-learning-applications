"""Dimensions of the two-stage single-leg cartridge. Coordinates in mm, angles in degrees."""

import os, sys

sys.dont_write_bytecode = True
for k in ("VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
from pathlib import Path
import numpy as np
import json, csv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
# Reuse the parent only for the final foot linkage and an independent check of phase.
import validate

q = json.loads((HERE.parent / "motor.json").read_text())["2"]
R = 30.0
out = 15.0
D = R * np.array([complex(*q[1:3]), complex(*q[3:5])])
O = np.array([sum(D), D[1], 0j])
slot = (16.0, 44.0)
width = 6.05
pin = 6.0
halfwidth = 8.0
frame = (-64.0, 64.0, -60.0, 72.0)
posts = [complex(x, y) for y in (-52, 64) for x in (-56, 56)]
dowels = [complex(-56, 40), complex(56, -30)]
washers = [(-0.90, 0), (8, 8.90), (18.10, 19), (27, 27.90), (37.10, 38), (46, 46.90)]
planes = [0, 19, 38]
cranks = [9, 28, 47]
slides = [14, 33]
shafts = [(-18, 13), (14, 32), (33, 51)]


def save(name, rows):
    with (HERE / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def unit(a):
    return np.exp(1j * np.deg2rad(a))


def deg(z):
    return np.rad2deg(np.angle(z))


def link(t, c=(0.0, 0.0), shift=0, origin=O):
    """c is signed transverse pin offset in each slot. Positive = CCW driving face."""
    a = [np.asarray(t, dtype=float) + q[0] + shift]
    p = []
    r = []
    leverage = []
    for stage in (0, 1):
        tip = origin[stage] + R * unit(a[-1])
        v = tip - origin[stage + 1]
        s = c[stage]
        h = np.sqrt(abs(v) ** 2 - s * s)
        # v = (h + i*s)*e_output, where h is distance along the slot.
        e = v / (h + 1j * s)
        an = a[-1] + deg(e / unit(a[-1]))
        leverage.append(R * np.cos(np.radians(a[-1] - an)) / h)
        p.append(tip)
        r.append(h)
        a.append(an)
        assert np.max(abs(tip - (origin[stage + 1] + unit(an) * (h + 1j * s)))) < 1e-11
    p.append(origin[2] + out * unit(a[-1]))
    return a, p, r, leverage


def features():
    rows = []

    def add(part, shape, x, y, d, end="", flat=""):
        rows.append(
            dict(
                part=part,
                shape=shape,
                x_mm=x,
                y_mm=y,
                diameter_mm=d,
                slot_other_x_mm=end,
                D_flat_x_mm=flat,
            )
        )

    for j, o in enumerate(O):
        add("F" + str(j), "sleeve", o.real, o.imag, 8)
        for z in posts:
            add("F" + str(j), "post", z.real, z.imag, 4.4)
        for z in dowels:
            add("F" + str(j), "dowel", z.real, z.imag, 3)
    for name, l in [("C30", 30), ("C15", 15), ("S", 44)]:
        add(name, "D", 0, 0, 6, flat=2.4)
        if name == "S":
            add(name, "slot", slot[0], 0, width, end=slot[1])
        else:
            add(name, "pin", l, 0, 4)
    save("holes.csv", rows)
    rows = []

    def body(name, center, start, stop, profile, note):
        rows.append(
            dict(id=name, axis=center, z_lo_mm=start, z_hi_mm=stop, profile=profile, note=note)
        )

    for j in range(3):
        o = "O" + str(j)
        z = planes[j]
        a = cranks[j]
        body(
            f"F{j}",
            o,
            z,
            z + 8,
            "128 x 132",
            "bearing plate, origin 64 mm right and 60 mm up from lower left",
        )
        body(f"B{j}", o, z, z + 8, "OD8 ID6.04", "fixed sleeve, flush ends")
        body(f"A{j}", o, *shafts[j], "OD6", "4 mm D-flat at each plate-mating end, round journal")
        for idx in (2 * j, 2 * j + 1):
            body(f"W{idx}", o, *washers[idx], "OD10 ID6.10", "thrust washer")
        body(f"C{j}", o, a, a + 4, "C30" if j < 2 else "C15", "D-flat faces pin")
        body(f"P{j} stem", "P" + str(j), a, a + 4, "OD4", "concentric with shoulder")
        body(
            f"P{j} shoulder",
            "P" + str(j),
            a + 4,
            a + (9.25 if j < 2 else 14),
            "OD6",
            "sliding contact" if j < 2 else "output stud",
        )
        if j:
            b = slides[j - 1]
            body(f"S{j}", o, b, b + 4, "S", "slot on same ray as crank")
    for j in range(2):
        body(f"H{j}", f"locator {j}", 0, 46, "OD2.99", "through all three plates")
    body("collar", "O0", -7, -1, "OD12 ID6", "input shaft retainer")
    for j in range(2):
        for i in range(4):
            body(
                f"D{j}{i}",
                f"corner {i}",
                planes[j] + 8,
                planes[j + 1],
                "OD10 ID4.4",
                "spacer for M4 through bolt",
            )
    save("stack.csv", sorted(rows, key=lambda r: r["z_lo_mm"]))


def inspect():
    full = np.linspace(0, 360, 72001)
    a, p, r, ratio = link(full)
    ref = validate.phase(full, q)
    err = max(abs(a[-1] - ref))
    assert err < 1e-10
    assert max(abs(link(np.array([290.0, 440.0]))[0][-1] - [290.0, 440.0])) < 1e-9
    tab = []
    for k in range(2):
        d = abs(D[k])
        rmin = R - d
        rmax = R + d
        alpha = np.degrees(np.arcsin(d / R))
        assert np.max(abs(a[k + 1] - a[k])) <= alpha + 1e-10
        end_gap = min(rmin - slot[0], slot[1] - rmax)
        radial_drift = np.sqrt(rmin**2 - ((width - pin) / 2) ** 2)
        assert radial_drift > slot[0] and rmax < slot[1]
        tab.append(
            dict(
                stage=k + 1,
                e_mm=d,
                r_min_mm=rmin,
                r_max_mm=rmax,
                pressure_deg=alpha,
                min_ratio=R / (R + d),
                max_ratio=R / (R - d),
                straight_end_reserve_mm=end_gap,
                wall_loaded_reserve_mm=min(radial_drift - slot[0], slot[1] - rmax),
                pin_to_washer_radial_mm=rmin - 3 - 5,
            )
        )
    save("stages.csv", tab)
    speed = ratio[0] * ratio[1]
    assert np.min(speed) > 0
    rows = []
    for i in range(0, len(full), 100):
        row = dict(
            t=full[i],
            phi0=a[0][i],
            phi1=a[1][i],
            phi2=a[2][i],
            r1=r[0][i],
            r2=r[1][i],
            pressure1=abs(a[1][i] - a[0][i]),
            pressure2=abs(a[2][i] - a[1][i]),
            ratio=speed[i],
        )
        for j in range(3):
            row[f"P{j}x"] = p[j][i].real
            row[f"P{j}y"] = p[j][i].imag
        rows.append(row)
    save("cycle.csv", rows)
    asm = []
    for t in [0, 290, 365, 440]:
        B, P, L, _ = link(t)
        for j in range(3):
            asm.append(
                dict(
                    input_deg=t,
                    stage=j,
                    x_mm=O[j].real,
                    y_mm=O[j].imag,
                    arm_deg=B[j],
                    pin_x_mm=P[j].real,
                    pin_y_mm=P[j].imag,
                    slot_r_mm=L[j - 1] if j else "",
                )
            )
    save("stations.csv", asm)
    margins = []
    for name, idx, sweep in [
        ("C0", 0, 38),
        ("C1", 1, 38),
        ("C2", 2, 23),
        ("S1", 1, 52),
        ("S2", 2, 52),
    ]:
        z = O[idx]
        dist = min(abs(z - h) for h in posts) - sweep - 5
        wall = (
            min(z.real - frame[0], frame[1] - z.real, z.imag - frame[2], frame[3] - z.imag) - sweep
        )
        dowel = min(abs(z - h) for h in dowels) - sweep - 1.5
        assert dowel > 6
        margins.append(
            dict(
                body=name,
                envelope_mm=sweep,
                post_gap_mm=dist,
                dowel_gap_mm=dowel,
                inside_frame_mm=wall,
            )
        )
    save("envelopes.csv", margins)
    assert all(min(row["post_gap_mm"], row["inside_frame_mm"]) > 7 for row in margins)
    assert min(shafts[j + 1][0] - shafts[j][1] for j in range(2)) == 1
    with (HERE.parent / "comparison.csv").open() as f:
        bench = next(z for z in csv.DictReader(f) if z["stages"] == "2")
    t = np.linspace(290, 440, 30001)
    nominal = link(t)[0][-1]
    step = validate.step

    def toe(b):
        M, c = validate.mechanism(validate.original, b)
        assert c.min() > 0
        return M[-1]

    def stats(b):
        tip = toe(b)
        resid = tip.real - step * (t - 290) / 150
        return dict(
            drift_mm=np.ptp(resid),
            step_mm=np.ptp(tip.real),
            refit_drift_mm=validate.drift(tip),
            tip_ripple_mm=np.ptp(tip.imag),
        )

    assert abs(stats(nominal)["drift_mm"] - float(bench["drift"])) < 1e-9
    # Independent wall choices account for a loss of preload or load reversal.
    rows = []
    for gap in [0.0, 0.02, 0.05, 0.10, 0.20]:
        choices = [(0, 0)] if gap == 0 else [(1, 1), (-1, -1), (1, -1), (-1, 1)]
        bodies = []
        for i, j in choices:
            c = (i * gap / 2, j * gap / 2)
            b = link(t, c)[0][-1]
            resid = toe(b).real - step * (t - 290) / 150
            bodies.append(resid)
            rows.append(
                dict(
                    clearance_mm=gap,
                    wall1=i,
                    wall2=j,
                    max_phase_deg=max(abs(b - nominal)),
                    **stats(b),
                    envelope_mm="",
                )
            )
        for row in rows[-len(choices) :]:
            row["envelope_mm"] = np.ptp(bodies)
    save("backlash.csv", rows)
    diff = link(full, (-0.025, -0.025))[0][-1] - link(full, (0.025, 0.025))[0][-1]
    result = dict(
        phase_error_deg=err,
        speed_ratio_min=speed.min(),
        speed_ratio_max=speed.max(),
        full_cycle_play_max_deg=diff.max(),
        crank_tip_play_mm=2 * out * np.sin(np.deg2rad(diff.max() / 2)),
        nearest_axes_mm=abs(O[0] - O[2]),
        shaft_axial_separation_mm=shafts[2][0] - shafts[0][1],
        input_offset=q[0],
    )
    (HERE / "checks.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)


def registration():
    # Same unit-disc perturbations in both trials. Translation of a plate only.
    rng = np.random.default_rng(2027010101)
    count = 512
    u = np.sqrt(rng.random((3, count))) * np.exp(2j * np.pi * rng.random((3, count)))
    t = np.linspace(290, 440, 1501)
    rows = []
    summ = []
    for r in (0.2, 0.005):
        origin = O[:, None, None] + r * u[:, :, None]
        a, p, rho, rat = link(t, (0.025, 0.025), origin=origin)
        M, c = validate.mechanism(validate.original, a[-1])
        assert np.min(c) > 0
        drift = np.ptp(M[-1].real - validate.step * (t - 290) / 150, axis=1)
        for j in range(count):
            row = dict(shift_limit_mm=r, trial=j, drift_fixed_mm=drift[j])
            for k in range(3):
                row[f"dx{k}"] = r * u[k, j].real
                row[f"dy{k}"] = r * u[k, j].imag
            rows.append(row)
        summ.append(
            dict(
                shift_limit_mm=r,
                median_mm=np.median(drift),
                p95_mm=np.quantile(drift, 0.95),
                max_mm=drift.max(),
            )
        )
    save("registration.csv", rows)
    save("registration_summary.csv", summ)


if __name__ == "__main__":
    features()
    inspect()
    registration()
