"""Remove the Gaussian rounding and measure acceleration at the same off-grid phases."""

from machine import *
from unseen import examples, target

out = []


def one(family, label, q):
    for key in ["smooth", "sharp"]:
        p, flag = clock(q, N * 8, "slow")
        sm = p if key == "sharp" else gauss(p, 1.9 * 8, axis=0, mode="wrap")
        r = np.round(envelope(sm + BASE), 5)
        y = contact(r, 4, R, 0.125)
        m = metrics(p[1::2], y, flag[1::2])
        accel = np.abs(np.roll(y, 1, axis=0) + np.roll(y, -1, axis=0) - 2 * y) * (len(y) / TAU) ** 2
        out.append(
            [
                family,
                label,
                key,
                m["rms"],
                m["peak"],
                m["angle"],
                accel.max(),
                (accel**2).mean() ** 0.5,
            ]
        )
        if family == "alphabet" and key == "sharp":
            np.savetxt(
                "precise/" + label + ".csv",
                np.c_[np.arange(N) / 4, r, flag[::8] * 1],
                delimiter=",",
                header="angle_deg,x_radius_mm,y_radius_mm,pen_down",
                comments="",
                fmt=["%.2f", "%.5f", "%.5f", "%d"],
            )


Path("precise").mkdir(exist_ok=True)
for l, q in targets():
    one("alphabet", l, q)
for family, label, closed, z in examples():
    one(family, label, target(z, closed))
with open("sharp.csv", "w") as f:
    w = csv.writer(f)
    w.writerow(
        "family case design rms_mm peak_mm angle_deg peak_curvature_mm_per_rad2 rms_curvature_mm_per_rad2".split()
    )
    w.writerows(out)
for letter in (True, False):
    for key in ["smooth", "sharp"]:
        a = np.array([r[3:] for r in out if (r[0] == "alphabet") == letter and r[2] == key])
        print(
            letter,
            key,
            np.mean(a, axis=0),
            np.median(a, axis=0),
            np.max(a, axis=0),
            sum(a[:, 2] > 30),
        )
