"""Second pass. Fit on 2001–25, compare harmonics and manufacture, retest 1901–2000."""

from score import *
from math import pi


def fit_again():
    frozen = json.loads(Path("models.json").read_text())
    t, y = np.loadtxt("reference.csv", delimiter=",", skiprows=1, unpack=True)
    t, y = t[t < start], y[t < start]
    four = frozen["profile"]["cams"]
    extra = dict(name="latitude", order=1, **synthesize(2 * latitude))
    five = four + [extra]
    tests = {n: frozen[n] for n in ["mean", "variation", "profile"]}
    tests["five"] = fit(t, y, five)
    tests["swap"] = fit(t, y, [*four[:3], extra])
    tests["wrong_period"] = fit(t, y, [*four, dict(name="2M", order=1, f=four[0]["f"] * 2)])
    # Same gears, astronomical coefficients. J2000 mean arguments at UT noon + 64 s.
    # Anchor both angular rates to the middle of calibration, then refit the one dial zero.
    init = np.array(
        [134.9633964, 357.5291092, 2 * 297.8501921 - 134.9633964, 297.8501921, 2 * 93.272095]
    )
    true = np.array([lunar, solar, 2 * D - lunar, D, 2 * latitude])
    ph0 = np.deg2rad(
        init + 360 * (true * 64 / 86400 + (true - [c["f"] for c in five]) * np.mean(t))
    )
    amps = [
        [6.288774, 0.213618],
        [-1.914602 - 0.185116, -0.019993],
        [1.274027],
        [0, 0.658314],
        [-0.114332],
    ]
    for j in [4, 5]:
        w = [0.0]
        cams = [dict(c, order=len(amp)) for c, amp in zip(five[:j], amps)]
        for a, amp in zip(ph0, amps[:j]):
            for k, r in enumerate(amp, 1):
                w.extend([float(r * np.cos(k * a)), float(r * np.sin(k * a))])
        w[0] = float(diff(y - 360 * t * f0 - design(t, cams) @ w).mean())
        tests["series" + str(j)] = dict(cams=cams, offset=w[0], weights=w)
    # true reduction control: retune phase offsets, use the same elementary harmonics
    tests["simple5"] = fit(t, y, tests["series5"]["cams"])
    Path("revised.json").write_text(json.dumps(tests, indent=2) + "\n")
    return tests


def coefficients(m):
    idx = 1
    for cam in m["cams"]:
        n = cam["order"]
        yield cam, np.asarray(m["weights"][idx : idx + n * 2]).reshape(-1, 2)
        idx += n * 2


def envelope(m):
    alpha = np.linspace(0, 2 * pi, 3600, endpoint=False)
    d = {"angle_deg": np.rad2deg(alpha)}
    checks = []
    for cam, w in coefficients(m):
        h = np.full_like(alpha, 32.0)
        hp = np.zeros_like(alpha)
        hpp = hp.copy()
        margin = 32
        extension = 0.0
        for k, (a, b) in enumerate(w, 1):
            r = 2 * (-a * np.sin(k * alpha) + b * np.cos(k * alpha))
            h += r
            hp += 2 * k * (-a * np.cos(k * alpha) - b * np.sin(k * alpha))
            hpp -= k * k * r
            margin -= abs(1 - k * k) * 2 * np.hypot(a, b)
            extension += k * 2 * np.hypot(a, b)
        # convex support h(theta); roller substitute: flat translating foot, width 32 mm
        assert margin > 0 and extension < 16
        name = cam["name"]
        d[name + "_x"] = h * np.cos(alpha) - hp * np.sin(alpha)
        d[name + "_y"] = h * np.sin(alpha) + hp * np.cos(alpha)
        assert np.allclose(d[name + "_x"] * np.cos(alpha) + d[name + "_y"] * np.sin(alpha), h)
        checks.append(
            dict(
                cam=name,
                min_radius_bound_mm=float(margin),
                max_offset_bound_mm=float(extension),
                min_lift_mm=float(min(h) - 32),
                max_lift_mm=float(max(h) - 32),
            )
        )
    np.savetxt(
        "flat.csv",
        np.array(list(d.values())).T,
        delimiter=",",
        header=",".join(d),
        comments="",
        fmt="%.7f",
    )
    Path("foot.json").write_text(json.dumps(checks, indent=2) + "\n")
    return d


def chord(t, m):
    yy = 360 * f0 * t + m["offset"]
    for cam, w in coefficients(m):
        phi = np.arange(180) * 2 * pi / 180
        r = np.full_like(phi, 32.0)
        for k, (a, b) in enumerate(w, 1):
            r += 2 * (-a * np.sin(k * phi) + b * np.cos(k * phi))
        r = np.round(20 * r) / 20
        u = (-cam["f"] * t * len(r)) % len(r)
        j = np.floor(u).astype(int)
        f = u - j
        r0, r1 = r[j % len(r)], r[(j + 1) % len(r)]
        s = 2 * pi / len(r)
        yy += (r0 * r1 * np.sin(s) / (r1 * np.sin((1 - f) * s) + r0 * np.sin(f * s)) - 32) / 2
    return yy


def support_table(d):
    from scipy.spatial import ConvexHull

    tabs = []
    for cam in ["anomaly", "year", "evection", "variation", "latitude"]:
        xy = np.array([d[cam + "_x"], d[cam + "_y"]]).T[::20]
        xy = np.round(xy * 20) / 20
        hull = xy[ConvexHull(xy).vertices]
        phi = np.arange(36000) * 2 * pi / 36000
        normals = np.vstack([np.cos(phi), np.sin(phi)])
        vals = []
        for part in np.array_split(normals, 100, axis=1):
            dots = hull @ part
            pt = hull[np.argmax(dots, axis=0)]
            assert abs(pt[:, 0] * part[1] - pt[:, 1] * part[0]).max() < 16
            vals.extend(dots.max(axis=0))
        tabs.append(np.asarray(vals))
    return tabs


def flat(t, m, profiles):
    y = 360 * f0 * t + m["offset"]
    for r, c in zip(profiles, m["cams"]):
        u = (-c["f"] * t * len(r)) % len(r)
        j = np.floor(u).astype(int)
        f = u - j
        y += ((1 - f) * r[j % len(r)] + f * r[(j + 1) % len(r)] - 32) / 2
    return y


def measure():
    tests = fit_again()
    d = envelope(tests["five"])
    profiles = support_table(d)
    variants = {name: lambda t, m=m: predict(t, m) for name, m in tests.items()}
    variants["chord4"] = lambda t: chord(t, tests["profile"])
    variants["flat4"] = lambda t: flat(t, tests["profile"], profiles[:4])
    variants["flat5"] = lambda t: flat(t, tests["five"], profiles)
    out = {}
    for src, batch in [("nasa.html", "future"), ("nasa1901.html", "past")]:
        rows = [r for r in events(src) if batch == "past" or r[0] >= start]
        t, q, dates = zip(*rows)
        print(batch, len(t), dates[0], dates[-1])
        t, q = np.array(t), np.array(q)
        test, y = np.loadtxt("reference.csv", delimiter=",", skiprows=1, unpack=True)
        test, y = test[test >= start], y[test >= start]
        err = {}
        summary = {}
        for name, fun in variants.items():
            e = err[name] = crossings(t, q, fun)
            summary[name] = dict(
                n=len(e),
                minutes=statistics(e),
                under15=int(sum(abs(e) <= 15)),
                quarterly=[statistics(e[q == j])["mae"] for j in range(4)],
            )
            if batch == "future":
                summary[name]["angle"] = statistics(diff(fun(test) - y))
            print(
                name,
                *[round(summary[name]["minutes"][k], 3) for k in ["mae", "p95", "max"]],
                summary[name]["under15"],
                round(summary[name].get("angle", {}).get("mae", 0), 4),
            )
        print("wins", sum(abs(err["five"]) < abs(err["profile"])))
        out[batch] = summary
        with open(batch + ".csv", "w") as f:
            w = csv.writer(f)
            w.writerow(["NASA_UT", "quarter", *err])
            for d, j, *vals in zip(dates, q, *err.values()):
                w.writerow([d, j, *("%.6f" % a for a in vals)])
    Path("retest.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    measure()
