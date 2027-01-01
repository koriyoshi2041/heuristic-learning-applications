"""Geological stress test with basalt held fixed on the vegetated side."""

from batch import *
from limits import rock, methods
from examples import mimic, labels
import csv, json


def check():
    frames = {}
    summary = []
    for key, mask in [("rock", select("ER")), ("all", EXT)]:
        for method, b in methods.items():
            m = A[mask]
            sub = ConvexHull(m[:, ix(b)]).vertices
            for u, ground in [("fresh", FRESH), ("weathered", get("US|Basalt_weathered"))]:
                for f in [0, 0.05, 0.1, 0.2]:
                    target = f * MAPLE + (1 - f) * ground
                    d, x = mimic(m[sub], target, b)
                    summary.append([key, method, u, f, d])
                    if u == "fresh" and f == 0.1:
                        frames[key + "_" + method] = dict(
                            centers=b,
                            distance=d,
                            mix=labels(N[mask][sub], x),
                            target=target[ix(b)].tolist(),
                            copy=(x @ m[sub][:, ix(b)]).tolist(),
                        )
                        print(key, method, round(d, 6), flush=True)
    (D / "scene.json").write_text(json.dumps(frames, indent=2) + "\n")
    with (D / "scene.csv").open("w") as h:
        w = csv.writer(h)
        w.writerow(["background", "method", "basalt", "maple", "distance"])
        w.writerows(summary)


if __name__ == "__main__":
    check()
