"""Per-row diagnostics for the Kepler labelled series, no sequence metadata."""

from kepler_data import *
from scipy.signal import find_peaks
from scipy.fft import rfft, irfft
from sklearn.metrics import roc_auc_score, average_precision_score


def peaks(x, w):
    # Pick smoothed dips that also stand above noise at the individual samples.
    # Estimate a linearly changing baseline via symmetric shoulder averages.
    m = smooth(x, w)
    d = np.roll(m, 2 * w, axis=1) / 2 + np.roll(m, -2 * w, axis=1) / 2 - m
    d[:, : 3 * w] = 0
    d[:, -3 * w :] = 0
    s = np.maximum(np.median(abs(d), axis=1, keepdims=True), 1.0e-5) * 1.4826
    z = d / s
    # Penalize narrow single-sample excursions; all w-subwindows should dim.
    y = np.minimum(
        np.minimum(z, np.roll(z, w // 3, axis=1)), np.roll(z, -w // 3, axis=1)
    )
    r = np.where(y == maximum_filter1d(y, 45, axis=1), y, 0)
    q = np.sort(np.partition(r, -6, axis=1)[:, -6:])[:, ::-1]
    start = 4 * w
    out = {}
    # Test periodic recurrence against the opposite (brightening) template.
    for kind, f in [
        ("dip", y),
        (
            "peak",
            np.minimum(
                np.minimum(-z, np.roll(-z, w // 3, axis=1)),
                np.roll(-z, -w // 3, axis=1),
            ),
        ),
    ]:
        clipped = np.clip(f - 2, 0, 8)
        xcorr = irfft(abs(rfft(clipped, n=6400, axis=1)) ** 2, axis=1)[:, :1600]
        xcorr = xcorr / (1 + xcorr[:, 0:1] ** 0.5)
        r = np.where(f == maximum_filter1d(f, 45, axis=1), f, 0)
        q = np.sort(np.partition(r, -6, axis=1)[:, -6:])[:, ::-1]
        out[kind + "2"] = q[:, 1]
        out[kind + "3"] = q[:, 2]
        out[kind + "5"] = q[:, 4]
        out[kind + "repeat"] = np.max(xcorr[:, start:], axis=1)
        out[kind + "triplet"] = np.max(
            np.minimum(xcorr[:, start:800], xcorr[:, start * 2 : 1600 : 2]), axis=1
        )
    for k in ["2", "3", "5", "repeat", "triplet"]:
        out["ratio" + k] = out["dip" + k] / (1 + out["peak" + k])
    return pd.DataFrame(out).add_suffix("_w" + str(w))


def extract(x):
    return pd.concat([peaks(x, w) for w in (5, 11, 21)], axis=1)


def assess(f, y):
    rows = []
    for name, s in f.items():
        rows.append(
            [
                name,
                roc_auc_score(y, s),
                average_precision_score(y, s),
                y[np.argsort(-s.values)[:50]].sum(),
            ]
        )
    print(
        pd.DataFrame(rows, columns=["name", "auc", "ap", "top50"])
        .sort_values("ap", ascending=False)
        .head(20)
        .to_string(index=False)
    )


if __name__ == "__main__":
    x, y = load("Train")
    f = pd.concat(
        [extract(batch) for batch in np.array_split(x, 15)], ignore_index=True
    )
    f.to_csv("transit_dev.csv", index=False)
    assess(f, y)
