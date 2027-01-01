import pandas as pd, numpy as np
from transits import assess


def hand(f):
    a = f["diprepeat_w5"]
    b = f["diptriplet_w5"]
    p = f["peakrepeat_w5"]
    r = f["balance1"].clip(0.1, 3)
    x = f["balance5"].clip(0.1, 3)
    # A candidate dip should repeat, and should not look like a generic brightening.
    stability = (a * (b + 1)) ** 0.5
    return pd.DataFrame(
        dict(
            repeat=a,
            triplet=b,
            stable=stability,
            opposite=stability / np.sqrt(1 + p),
            contrast=stability * r,
            balanced=stability * x,
            smoothed=stability * np.sqrt(r * x),
            contrast_repeat=a * r,
            contrast_triplet=b * r,
            bright=stability / (1 + f.bright1_3 / 10),
            broad=stability * r / np.sqrt(1 + p),
            no_repeat=r,
            combined=stability * np.sqrt(r * x) / np.sqrt(1 + p),
        )
    )


if __name__ == "__main__":
    f = pd.concat(
        [pd.read_csv(k) for k in ("kepler_dev.csv", "transit_dev.csv")], axis=1
    )
    print(
        f.nlargest(15, "diprepeat_w5")[
            [
                "label",
                "diprepeat_w5",
                "diptriplet_w5",
                "peakrepeat_w5",
                "balance1",
                "balance5",
            ]
        ]
    )
    assess(hand(f), f.label.values)
