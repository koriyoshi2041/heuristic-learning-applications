"""Re-implement DTU top88 stop and objective timing on a half MBB."""

from fem import Beam, spatial, oc, np
import csv


def solve(w, h, f=0.5, p=3, r=1.5, ft=1, steps=500):
    b = Beam(w, h, True)
    H = spatial(w, h, r)
    scale = H @ np.ones(w * h)
    vol = H @ (1 / scale) if ft == 2 else np.ones(w * h)
    x = np.full(w * h, f)
    rho = x
    history = []
    for i in range(1, steps + 2):
        b.factor(1e-9 + (1 - 1e-9) * rho**p)
        u = b.load([0])
        se = b.energies(u)[0]
        C = b.c([0], u)[0]
        grad = -p * (1 - 1e-9) * rho ** (p - 1) * se
        grad = (H @ (grad * x)) / scale / np.maximum(0.001, x) if ft == 1 else H @ (grad / scale)
        z = oc(x, grad, vol, f * w * h, dtustop=True)
        ch = np.max(np.abs(z - x))
        if i > 1 and (history[-1][-1] <= 0.01 or i > steps):
            return history, C, rho
        x = z
        rho = (H @ x) / scale if ft == 2 else x
        history.append([w, h, f, p, r, ft, i, C, rho.mean(), ch])
    raise RuntimeError()


if __name__ == "__main__":
    with open("classic.csv", "w") as stream:
        o = csv.writer(stream)
        o.writerow(
            "width height budget p radius filter iteration C_before volume_after change".split()
        )
        for a in [
            (60, 20, 0.5, 3, 1.5, 1),
            (60, 20, 0.5, 3, 1.5, 2),
            (120, 40, 0.5, 3, 3.5, 1),
            (120, 40, 0.5, 3, 3.5, 2),
        ]:
            rows, C, rho = solve(*a)
            o.writerows(rows)
            print(rows[-1], "final=", C)
            np.savetxt(
                "layouts/mbb%d_%d.csv" % (a[0], a[-1]),
                rho.reshape(a[1], a[0]),
                fmt="%.9f",
                delimiter=",",
            )
