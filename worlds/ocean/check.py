"""Verify transformed settling speeds and continuous angular performance bounds."""

import math, csv
from pathlib import Path
from statistics import mean


def rows(name):
    with (Path(__file__).resolve().parent / name).open() as f:
        return list(csv.DictReader(f))


earth = rows("earth.csv")
model = rows("settling.csv")
assert len(earth) == len(model) == 51
speeds = []
for a, b in zip(earth, model):
    assert all(a[k] == b[k] for k in a)
    d, v = float(a["diam_mm"]), float(a["obs_mm_s"])

    def drag(v, nu):
        return nu * v * (1 + 0.15 * (v * d / nu) ** 0.687)

    speed = float(b["sim_mm_s"])
    assert speed > 0 and abs(drag(speed, 1.8) - drag(v, 1.2) * 0.12 / 9.81) < 1e-12
    speeds.append(speed)
U = 0.1
mu = mean(speeds)
assert max(speeds) < U


def jensen(n, angle):
    # The positive part is convex. Replacing each particle speed by its mean gives a lower bound.
    # Between active-set changes the active cosines sum to a nonnegative number,
    # so flux is concave in azimuth. Check the grid points next to each change.
    rad = math.radians(0.025)
    tilt = math.radians(angle)
    interval = math.tau / n
    upper = round(interval / 2 / rad)
    least = math.inf
    for t in range(3601):
        a = (U * math.cos(t * rad) - mu) * math.cos(tilt)
        b = U * math.sin(t * rad) * math.sin(tilt)
        indices = [0, upper]
        if abs(a) < b:
            boundary = abs(math.remainder(math.acos(-a / b), interval)) / rad
            indices.extend([math.floor(boundary), math.ceil(boundary)])
        for j in indices:
            flux = sum(max(0, a + b * math.cos(i * interval + j * rad)) for i in range(n)) / n
            least = min(least, flux)
    # Worst angular interpolation loss for both half-grid offsets combined.
    return least - U * rad


def ceiling(n):
    # Two limiting flow directions bound every common tilt on an even regular ring.
    horizontal = U * sum(max(0, math.sin(i * math.tau / n)) for i in range(n)) / n
    axial = U - mu
    return horizontal * axial / math.hypot(horizontal, axial)


data = {
    int(row["faces"]): row
    for row in rows("results.csv")
    if row["name"] == "Enceladus" and float(row["flow_mm_s"]) == U
}
for n in (3, 5):
    bound = jensen(n, float(data[n]["tilt_deg"]))
    cap = ceiling(n + 1)
    assert bound > cap and float(data[n]["crown_est"]) > bound
    assert float(data[n + 1]["crown_est"]) < cap
    print(
        n,
        "panels lower bound vs",
        n + 1,
        "panels upper bound (µm/s)",
        round(1000 * bound, 4),
        round(1000 * cap, 4),
    )
assert abs(bound - 0.028044808531759) < 1e-10 and abs(cap - 0.02759963889197) < 1e-10
assert 4.8 < bound / mu < 4.81 and abs(mu - float(data[5]["drift_up"])) < 1e-12
print("Equivalent L/day at 10 cm², fixed lower bound and drifting", bound * 86.4, mu * 86.4)
t = {float(r["flow_mm_s"]): r for r in rows("transition.csv")}
assert float(t[0.0225]["any_fixed_upper"]) < mu < float(t[0.024]["crown_lower"])
study = rows("transfer.csv")
decisions = {r["group"]: r["certified"] for r in study if float(r["ratio"]) == 0.251}
assert decisions["250m"] == "drift" and decisions["250m+5%ballast"] == "fixed"
print("OK")
