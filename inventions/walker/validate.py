"""Independent post-fit checks. Run without any fitting or I/O from the web."""

from walk import *


def phase(t, q):
    # Sum signed angles, independent of the unit-vector recurrence in motor.py.
    a = np.radians(t + q[0])
    for u, v in zip(q[1::2], q[2::2]):
        a += np.arctan2(v * np.cos(a) - u * np.sin(a), 1 + u * np.cos(a) + v * np.sin(a))
    return np.degrees(a)


def put(name, rows):
    with (here / (name + ".csv")).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def load(n):
    return json.loads((here / (n + ".json")).read_text())


def arc(x, q, t):
    alpha = phase(t, q)
    P, c = mechanism(x, alpha)
    assert c.min() > 0
    return P[-1]


def drift(p):
    return np.ptp(p.real - np.linspace(p.real[0], p.real[-1], len(p)))


models = {"0": [0.0], **load("motor")}
step = planex(original)[4]


def compare():
    rows = []
    wave = []
    tbl = []
    for k, q in models.items():
        a = np.arange(0, 360, 5.0)
        p = arc(original, q, a)
        on = p.imag < p.imag.min() + 1.0
        assert np.array_equal(a[on], a[(a <= 80) | (a >= 290)])
        assert (
            np.max(
                abs(np.mod(phase(np.array([290.0, 440.0]), q) - [290.0, 440.0] + 180, 360) - 180)
            )
            < 1e-8
        )
        t = np.linspace(290, 440, 30001)
        p = arc(original, q, t)
        assert abs(np.ptp(p.real) - step) < 1e-8 and np.all(np.diff(p.real) > 0)
        full = np.linspace(180, 540, 72001)
        pt = arc(original, q, full)
        speed = np.diff(phase(full, q)) * 200
        f = arc(original, q, np.arange(290, 441, 5.0))
        row = dict(
            stages=k,
            n_on_72=sum(on),
            step=round(np.ptp(f.real), 10),
            lift72=np.ptp(arc(original, q, a).imag),
            lift=np.ptp(pt.imag),
            ripple=np.ptp(p.imag),
            drift72=drift(f),
            drift=drift(p),
            min_speed=speed.min(),
            max_speed=speed.max(),
            max_stance_speed_error=np.max(abs(np.diff(p.real) * 200 / (step / 150) - 1)),
        )
        for threshold in [0.75, 1, 1.25, 1.5]:
            mask = pt.imag < pt.imag.min() + threshold
            assert np.diff(np.flatnonzero(mask)).max() == 1
            y = pt[mask]
            u = full[mask]
            tbl.append(
                dict(
                    stages=k,
                    tolerance=threshold,
                    enter=u[0],
                    leave=u[-1],
                    span=np.ptp(u),
                    stride=np.ptp(y.real),
                    drift_refit=drift(y),
                    drift_fixed=np.ptp(y.real - (u - u[0]) * step / 150),
                )
            )
        for m, h, z, e in zip(
            full[::100],
            phase(full, q)[::100],
            pt[::100],
            pt.real[::100] - p[0].real - (full[::100] - 290) * step / 150,
        ):
            wave.append(dict(stages=k, input=m, crank=h, x=z.real, y=z.imag, error=e))
        print(k, "drift", row["drift"], row["drift72"], "v", speed.min(), speed.max())
        rows.append(row)
    put("comparison", rows)
    put("contacts", tbl)
    put("curves", wave)
    rows = []
    for n, x in [
        ("Original", original),
        ("length-optimized", np.array(load("min1.0")["x"])),
        *reference(),
    ]:
        v = planex(x)
        rows.append(
            dict(
                name=n,
                samples=v[0],
                windows=v[1],
                start=v[2],
                end=v[3],
                stride=v[4],
                lift=v[5],
                drift=v[6],
                height=v[7],
                sin2=v[8],
            )
        )
    put("alternate_legs", rows)


def robustness():
    rng = np.random.default_rng(774913)
    rows = []
    table = []
    # Paired manufacturing errors. Independent across dimensions, same leg for all motors.
    t = np.linspace(290, 440, 1501)
    for i in range(512):
        x = original + rng.uniform(-0.05, 0.05, 12)
        centers = rng.uniform(-0.05, 0.05, (4, 2))
        radii = rng.uniform(-0.05, 0.05, 3)
        index = rng.uniform(-0.05, 0.05)
        for k, q in models.items():
            r = [q[0] + index]
            for j, (u, v) in enumerate(zip(q[1::2], q[2::2])):
                r.extend((30 * np.array([u, v]) + centers[j] - centers[j + 1]) / (30 + radii[j]))
            p = arc(x, r, t)
            rows.append(
                dict(
                    trial=i,
                    stages=k,
                    drift_fixed=np.ptp(p.real - (t - 290) * step / 150),
                    step=p[-1].real - p[0].real,
                    ripple=np.ptp(p.imag),
                    drift_refit=drift(p),
                )
            )
    put("tolerances", rows)
    d = np.reshape([r["drift_fixed"] for r in rows], (-1, 4))
    for j, x in enumerate(d.T):
        r = dict(
            stages=j,
            n=len(x),
            median=np.median(x),
            p95=np.quantile(x, 0.95),
            worst=x.max(),
            wins=int((x < d[:, 0]).sum()),
        )
        print(r)
        table.append(r)
    put("robustness", table)


if __name__ == "__main__":
    compare()
    robustness()
