"""Fit and export ideal mechanical cam profiles. Calibrate only on 2001–25."""

from itertools import combinations_with_replacement as comb
from math import prod
from pathlib import Path
from datetime import datetime
from bisect import bisect_left
from fractions import Fraction as F
import numpy as np
import json
from gear import P

# Mean rates from Meeus, Astronomical Algorithms ch. 47. Solar, lunar anomaly, elongation.
f0 = 1 / float(P)
lunar, solar, D, latitude = np.array(
    [477198.8675055, 35999.0502909, 445267.1114034, 483202.0175233]
) / (360 * 36525)
epoch = datetime(2000, 1, 1, 12)
start = (datetime(2026, 1, 1) - epoch).total_seconds() / 86400


def diff(deg):
    return (deg + 180) % 360 - 180


def synthesize(tgt):
    # target: rev/day. Try tapping either the carrier or the day drive.
    for k in [1, 2, 3]:
        table = {}
        for g in comb(range(18, 104), k):
            table.setdefault(prod(g), g)
        v = sorted(table)
        best = (1e99,)
        for name, rate in [("carrier", 1 / P), ("day", F(1))]:
            for a in v:
                j = bisect_left(v, float(rate) * a / tgt)
                for b in v[max(0, j - 1) : j + 1]:
                    best = min(
                        best,
                        (abs(float(rate) * a / b - tgt), name, table[a], table[b], rate * a / b),
                    )
        err, name, num, den, r = best
        if err * 36525 * 360 < 0.5:
            break
    return dict(
        tap=name,
        drivers=num,
        wheels=den,
        speed=str(r),
        f=float(r),
        drift_deg_century=360 * 36525 * (float(r) - tgt),
    )


def design(t, shapes):
    cols = [np.ones_like(t)]
    for cam in shapes:
        for k in range(1, cam["order"] + 1):
            a = 2 * np.pi * cam["f"] * k * t
            cols.extend([np.sin(a), np.cos(a)])
    return np.asarray(cols).T


def fit(t, phase, cams):
    X = design(t, cams)
    Y = diff(phase - 360 * f0 * t)
    weights = np.linalg.lstsq(X, Y, rcond=None)[0]
    err = Y - X @ weights
    w = np.abs(np.fft.rfft(err, n=2**19))
    peak = np.argmax(w[1:]) + 1
    return dict(
        offset=float(weights[0]),
        weights=weights.tolist(),
        cams=cams,
        peak_days=2**19 / int(peak),
        rms_deg=float(np.mean(err**2) ** 0.5),
        mae_deg=float(np.mean(abs(err))),
    )


if __name__ == "__main__":
    t, y = np.loadtxt("reference.csv", delimiter=",", skiprows=1, unpack=True)
    t, y = t[t < start], y[t < start]
    models = {}
    cams = []
    for name, rate in [
        ("mean", 0),
        ("anomaly", lunar),
        ("year", solar),
        ("evection", 2 * D - lunar),
        ("variation", 2 * f0),
    ]:
        if rate:
            gear = (
                synthesize(rate)
                if name != "variation"
                else dict(
                    tap="carrier",
                    drivers=(),
                    wheels=(),
                    speed=str(1 / P),
                    f=f0,
                    drift_deg_century=0,
                )
            )
            cams.append(dict(name=name, **gear, order=2 if name == "variation" else 1))
            print(cams[-1])
        models[name] = fit(t, y, cams.copy())
        print(name, models[name]["peak_days"], models[name]["mae_deg"])
    models["profile"] = fit(t, y, [dict(c, order=h) for c, h in zip(cams, [3, 2, 2, 4])])
    print("profile", models["profile"]["peak_days"], models["profile"]["mae_deg"])
    Path("models.json").write_text(json.dumps(models, indent=2) + "\n")
