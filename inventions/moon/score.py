"""Reference event times and modeled phase crossings. All errors signed prediction − table."""

from learn import *
import csv


def events(source="nasa.html"):
    # Retain only time and phase from the reference columns of the two event tables.
    path = "past.csv" if source == "nasa1901.html" else "future.csv"
    with Path(path).open() as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        dt = datetime.fromisoformat(row["NASA_UT"])
        yield (dt - epoch).total_seconds() / 86400, int(row["quarter"]), row["NASA_UT"]


def predict(t, m):
    return 360 * f0 * t + design(t, m["cams"]) @ m["weights"]


def statistics(v):
    a = np.abs(v)
    return {
        k: float(x)
        for k, x in zip(
            ("mae", "p95", "max", "bias"), (a.mean(), np.percentile(a, 95), max(a), v.mean())
        )
    }


def crossings(event, q, fun):
    # Use the event only to specify cycle index, never its time within that cycle.
    target = 90 * q + 360 * np.round(event * f0 - 90 * q / 360)
    x = target / 360 / f0
    for _ in range(32):
        x -= diff(fun(x) - target) / (360 * f0)
    assert abs(diff(fun(x) - target)).max() < 1e-6
    return (x - event) * 1440


def contours(m):
    # radial knife edge, nominal polar follower lift in mm. cam angles in reverse rotation.
    rows = np.arange(3600) / 10
    cols = [rows]
    hdr = ["polar_deg"]
    i = 1
    for cam in m["cams"]:
        r = np.full_like(rows, 32.0)
        for k in range(1, cam["order"] + 1):
            a = -k * np.deg2rad(rows)
            r += 2 * (np.sin(a) * m["weights"][i] + np.cos(a) * m["weights"][i + 1])
            i += 2
        pressure = np.rad2deg(
            np.arctan(np.abs((np.roll(r, -1) - np.roll(r, 1)) / np.deg2rad(0.2) / r))
        ).max()
        print(cam["name"], r.min(), r.max(), pressure)
        cols.append(r)
        hdr.append(cam["name"] + "_mm")
    np.savetxt(
        "cams.csv", np.array(cols).T, delimiter=",", header=",".join(hdr), comments="", fmt="%.7f"
    )
    return np.array(cols[1:])


def evaluator(m, profiles):
    def run(t):
        y = 360 * f0 * t + m["offset"]
        for r, c in zip(profiles, m["cams"]):
            u = (-c["f"] * t * len(r)) % len(r)
            j = np.floor(u).astype(int)
            f = u - j
            y += ((1 - f) * r[j % len(r)] + f * r[(j + 1) % len(r)] - 32) / 2
        return y

    return run
