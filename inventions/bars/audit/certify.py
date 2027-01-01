"""Reconstruct squared lengths from exact archived coordinates, not rounded dimensions."""

from inspect_motion import *
import sys, subprocess


def main(key, letters):
    (ROOT / "work").mkdir(exist_ok=True)
    exe = ROOT / "work" / "circle"
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-O3",
            "-fno-fast-math",
            "-ffp-contract=off",
            str(ROOT / "circle.cpp"),
            "-o",
            str(exe),
        ],
        check=True,
    )
    d = data(key)
    sample = {
        r["letter"]: float(r["interior_deg"])
        for r in csv.DictReader((ROOT / (key + "_motion.csv")).open())
    }
    rows = []
    for k in letters or sorted(sample):
        a = Arm(d, k)
        goal = (np.sin(np.radians(sample[k])) ** 2) * 0.99
        text = f"{k} {a.n} {len(a.steps)} {goal}\n"
        text += "".join(f"{v.real!s} {v.imag!s}\n" for v in a.x)
        text += "".join(f"{t} {i} {j}\n" for t, i, j, *_ in a.steps)
        text += "1 0\n"
        ans = (
            subprocess.run([str(exe)], input=text, text=True, capture_output=True, check=True)
            .stdout.strip()
            .split(",")
        )
        _, ok, n, h, bound = ans
        rows.append(
            dict(
                letter=k,
                proved=ok,
                arc_count=n,
                max_depth=h,
                lower_sin_squared=bound,
                lower_deg=np.degrees(np.arcsin(np.sqrt(float(bound)))),
                sampled_deg=sample[k],
            )
        )
        print(k, ok, n, h, rows[-1]["lower_deg"], sample[k], flush=True)
    table(key + "_certificate" + ("_" + letters if letters else "") + ".csv", rows)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "")
