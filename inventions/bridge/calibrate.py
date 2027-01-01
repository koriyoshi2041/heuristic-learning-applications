"""A reference implementation determined using the independent DTU/Octave logs."""

from classic import *

with open("calibrate.csv", "w") as f:
    w = csv.writer(f)
    w.writerow("filter iter objective volume change".split())
    for ft, n, target, area in [
        (1, 106, 216.813662961875, 0.4998668996252272),
        (2, 144, 233.71457280741006, 0.5000038591141052),
    ]:
        rows, C, rho = solve(60, 20, 0.5, 3, 2.4, ft)
        w.writerows([ft, *a[-4:]] for a in rows)
        row = rows[-1]
        print(ft, len(rows), row[-3], row[-2])
        assert abs(rows[0][-3] - 1007.0221007181638) < 1e-6
        assert len(rows) == n and abs(row[-3] - target) < 1e-5 and abs(row[-2] - area) < 1e-7
