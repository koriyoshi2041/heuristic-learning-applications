"""Post-hoc exploration after the strong performance of Fourier RF."""

from kepler_data import *
from sklearn.metrics import average_precision_score


def spectral(x):
    freq = abs(np.fft.rfft(clean(x, 61).clip(-10, 10), axis=1))[:, 1:]
    freq = freq / np.maximum(1e-6, freq.mean(axis=1, keepdims=True))
    out = {}
    for bins in [2, 4, 8, 16]:
        for i, r in enumerate(np.array_split(freq, bins, axis=1)):
            out[f"b{bins}_{i}"] = r.mean(axis=1)
    out["std"] = freq.std(axis=1)
    out["q50"] = np.median(freq, axis=1)
    return pd.DataFrame(out)


if __name__ == "__main__":
    x, y = load("Train")
    f = spectral(x)
    print(
        pd.DataFrame(
            [
                (
                    k,
                    *[np.quantile(s[y == i], [0.05, 0.5, 0.95]) for i in (1, 0)],
                    max(average_precision_score(y, s), average_precision_score(y, -s)),
                )
                for k, s in f.items()
            ]
        )
        .sort_values(3, ascending=False)
        .head(10)
        .to_string(index=False)
    )
