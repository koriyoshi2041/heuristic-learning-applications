"""Reduce distinct manufactured profiles: turn the 1st harmonic into eccentricity,
the 2nd into a small difference between the two semi-axes."""

from refine import *


def convert(m, keep, rounding=False):
    part = []
    for j, (cam, w) in enumerate(coefficients(m)):
        a, b = w[0]
        dx, dy = 2 * b, -2 * a
        e = ang = 0.0
        if j in keep:
            a2, b2 = w[1]
            e = 2 * np.hypot(a2, b2)
            ang = 0.5 * np.arctan2(-a2, b2)
        r = 32 - e * e / 128  # cancel the leading DC term of the ellipse's support
        vals = [dx, dy, r + e, r - e, np.rad2deg(ang)]
        if rounding:
            vals = [round(float(z), 2) for z in vals]
        part.append(
            dict(
                name=cam["name"],
                f=cam["f"],
                **dict(zip(["dx", "dy", "a", "b", "tilt_deg"], map(float, vals))),
            )
        )
    return part


def signal(t, shape, zero):
    y = 360 * f0 * t + zero
    for s in shape:
        x = -t * 2 * pi * s["f"]
        z = x - np.deg2rad(s["tilt_deg"])
        h = (
            s["dx"] * np.cos(x)
            + s["dy"] * np.sin(x)
            + np.sqrt((s["a"] * np.cos(z)) ** 2 + (s["b"] * np.sin(z)) ** 2)
        )
        y += (h - 32) / 2
    return y


def draw(shape):
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="148mm" viewBox="0 0 420 148"><rect width="420" height="148" fill="white"/><g font-family="Arial" fill="#122C3C">',
        '<text x="8" y="11" font-size="5">Five flat-follower cams   /   1:1 in mm   /   Shaft marks only</text>',
        '<text x="8" y="19" font-size="3.6">At the epoch, the positive normal points right. Rotate clockwise in this view. For an upward follower, rotate each outline 90° counterclockwise.</text>',
    ]
    for j, c in enumerate(shape):
        x, y = 52 + 80 * j, 64
        dx, dy, a, b, ang = [c[k] for k in ("dx", "dy", "a", "b", "tilt_deg")]
        s.append(
            f'<g transform="translate({x},{y})" font-size="3.6"><g fill="none"><ellipse cx="{dx}" cy="{dy}" rx="{a}" ry="{b}" transform="rotate({ang} {dx} {dy})" stroke="#155F8C" stroke-width="0.22"/><path d="M-3,0H3 M0,-3V3" stroke="#BC4C1F" stroke-width="0.2"/><circle cx="{dx}" cy="{dy}" r="0.4" stroke="#00675D" stroke-width="0.2"/></g>'
        )
        s.append(
            f'<text y="46" x="-26" font-weight="bold">{j + 1}. {c["name"].capitalize()}</text><text y="52" x="-26">Centre ({dx:.2f}, {dy:.2f})</text><text y="58" x="-26">Radii {a:.2f}, {b:.2f}</text><text y="64" x="-26">Tilt {ang:.2f}°</text></g>'
        )
    s.append(
        '<text x="8" y="141" font-size="3.6">Red cross: shaft. Green circle: centre. Choose bore and working clearance for the physical shaft.</text><path d="M358 137v4h50v-4" fill="none" stroke="#122C3C" stroke-width="0.3"/><text x="376" y="136" font-size="3.6">50 mm</text></g></svg>'
    )
    Path("simple.svg").write_text("\n".join(s))


if __name__ == "__main__":
    m = json.load(open("revised.json"))["five"]
    result = {}
    t0, phase = np.loadtxt("reference.csv", delimiter=",", skiprows=1, unpack=True)
    for k, keep in [
        ("circles", []),
        ("one_ellipse", [3]),
        ("two_ellipses", [0, 3]),
        ("three_ellipses", [0, 1, 3]),
        ("four_ellipses", [0, 1, 2, 3]),
    ]:
        shapes = convert(m, keep, True)
        zero = float(np.mean(diff(phase[t0 < start] - signal(t0[t0 < start], shapes, 0))))
        fun = lambda t: signal(t, shapes, zero)
        out = dict(
            shapes=shapes,
            zero=zero,
            train_deg=statistics(diff(fun(t0[t0 < start]) - phase[t0 < start])),
        )
        result[k] = out
    # Fix the simplest design within 0.002° of fitted five-cam calibration MAE.
    selected = next(k for k, r in result.items() if r["train_deg"]["mae"] <= m["mae_deg"] + 0.002)
    draw(result[selected]["shapes"])
    print("selected", selected)
    for src, batch in [("nasa.html", "future"), ("nasa1901.html", "past")]:
        data = [e for e in events(src) if batch == "past" or e[0] >= start]
        t, q, dates = zip(*data)
        t, q = np.array(t), np.array(q)
        errors = {}
        for k, out in result.items():
            fun = lambda t: signal(t, out["shapes"], out["zero"])
            e = crossings(t, q, fun)
            out[batch] = statistics(e)
            if batch == "future":
                out["test_deg"] = statistics(diff(fun(t0[t0 >= start]) - phase[t0 >= start]))
            errors[k] = e
            print(
                batch,
                k,
                round(out["train_deg"]["mae"], 5),
                round(out["test_deg"]["mae"], 5),
                round(out[batch]["mae"], 4),
            )
        with open("shapes_" + batch + ".csv", "w") as f:
            w = csv.writer(f)
            w.writerow(["NASA_UT", "quarter", *errors])
            w.writerows(zip(dates, q, *[np.round(e, 6) for e in errors.values()]))
    Path("shapes.json").write_text(
        json.dumps(dict(selected=selected, variants=result), indent=2) + "\n"
    )
