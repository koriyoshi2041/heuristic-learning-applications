"""Evaluate off-grid roller contact, tool quantization, misregistration and changed roller radius."""

from machine import *
from math import pi


def plates(l, r, down):
    pieces = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="470mm" height="260mm" viewBox="0 0 470 260"><rect width="470" height="260" fill="white"/><g font-family="Arial" font-size="4" fill="#122C3C">',
        f'<text x="10" y="12" font-size="6">{l}   /   40 mm target   ·   4 mm rollers   ·   90 mm centres at zero displacement   ·   1:1</text>',
    ]
    for j, o in enumerate([117, 350]):
        a = -np.arange(N) * TAU / N
        pts = " ".join(
            "%.5f,%.5f" % (x, y) for x, y in zip(r[:, j] * np.cos(a), r[:, j] * np.sin(a))
        )
        pieces.append(
            f'<g transform="translate({o},130)"><polygon points="{pts}" stroke="#155F8C" stroke-width=".12" fill="none"/><circle r="3" stroke="#122C3C" stroke-width=".15" fill="none"/><path d="M0 0H30 M0 -2V2" stroke="#BC4C1F" stroke-width=".18"/><text x="0" y="9" text-anchor="middle">{"XY"[j]}  /  phase 0° →</text></g>'
        )
    pieces.append(
        '<text x="10" y="251">Clockwise rotation, both followers to the right. Centre hole shown for registration. See lift.csv for dry travel angles.</text><path d="M403,244v5h50v-5" stroke="#122C3C" stroke-width=".2" fill="none"/><text x="423" y="244">50 mm</text></g></svg>'
    )
    Path("plates").mkdir(exist_ok=True)
    Path("plates/" + l + ".svg").write_text("\n".join(pieces))


def main():
    out = []
    lift = []
    for l, q in targets():
        for key in ("base", "roll", "new"):
            r, p, down = build(q, key)
            # Four checks strictly between profile nodes. Rendered coordinates are not reused.
            clock_mode = "slow" if key == "new" else "linear"
            goal, flag = clock(q, N * 8, clock_mode)
            t = np.arange(N * 4) * 2 + 1
            if key == "new":
                plates(l, r, down)
                change = np.flatnonzero(down != np.roll(down, 1))
                lift.extend([l, j * 360 / N, int(down[j])] for j in sorted(set(change) | {0}))
            for case, rad, step, lag in [
                ("midpoints", 4.0, 0.0, 0),
                ("radial_50um", 4.0, 0.05, 0.0),
                ("roller_plus_50um", 4.05, 0.0, 0.0),
                ("phase_025", 4.0, 0.0, 0.25),
                ("phase_005", 4.0, 0.0, 0.05),
            ]:
                if key != "new" and case not in ["midpoints", "radial_50um"]:
                    continue
                a = np.round(r / step) * step if step else r
                if lag:
                    y = np.column_stack(
                        [
                            contact(a[:, i : i + 1], 4, rad, 0.125 + lag * i * N / 360)[:, 0]
                            for i in (0, 1)
                        ]
                    )
                else:
                    y = contact(a, 4, rad, 0.125)
                m = metrics(goal[t], y, flag[t])
                out.append([l, key, case, m["rms"], m["peak"], m["angle"]])
    with open("validation.csv", "w") as f:
        w = csv.writer(f)
        w.writerow("letter design test rms_mm peak_mm angle_deg".split())
        w.writerows(out)
    with open("lift.csv", "w") as f:
        w = csv.writer(f)
        w.writerow("letter degrees pen_down".split())
        w.writerows(lift)
    for k, c in sorted(set((r[1], r[2]) for r in out)):
        a = np.array([r[3:] for r in out if (r[1], r[2]) == (k, c)])
        print(k, c, a[:, 0].mean(), a.max(0))


if __name__ == "__main__":
    main()
