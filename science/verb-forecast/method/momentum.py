from forecast import *


def propose(hist, h):
    ok = np.isfinite(hist)
    xs = np.arange(len(hist))[ok]
    ys = hist[ok]
    target = len(hist) + (h - 1) / 2
    out = {}

    def angles(x):
        return np.arcsin(np.sqrt(x))

    def back(x):
        return np.sin(np.clip(x, 0, np.pi / 2)) ** 2

    for code, v in [("raw", ys), ("asin", angles(ys))]:
        latest = v[-2:].mean()

        def slope(w):
            x = xs[-w:]
            z = v[-w:]
            u = x - x.mean()
            rate = u @ z / (u @ u)
            noise = ((z - z.mean() - u * rate) ** 2).mean() ** 0.5
            return rate, noise

        short, noise = slope(4)
        for window in [6, 8, 10]:
            long, res = slope(window)
            # Stable sign is supported on the last four readings and on a longer horizon.
            consistent = short * long > 0
            delta = target - xs[-2:].mean()
            for blend in [0, 0.33, 0.67, 1]:
                rate = short * blend + (1 - blend) * long
                for gate in ["all", "agree", "soft", "snr"]:
                    g = {
                        "all": 1.0,
                        "agree": float(consistent),
                        "soft": 1.0 if consistent else 0.25,
                        "snr": (abs(rate) * delta)
                        / (abs(rate) * delta + noise + 1e-12),
                    }[gate]
                    for w in [0.5, 1, 1.5]:
                        y = latest + rate * delta * w * g
                        out[f"{code}/{window}/{blend}/{gate}/{w}"] = (
                            min(max(y, 0), 1) if code == "raw" else back(y)
                        )
    return out


def select():
    t = examples(10, 6)
    t = t[t.observed >= 4].copy()
    p = pd.DataFrame([propose(x, 6) for x in t.history], index=t.index)
    e = p.subtract(t.target, axis=0)
    r = pd.DataFrame(
        dict(
            rmse=(e**2).mean() ** 0.5,
            mae=e.abs().mean(),
            trimmed=e.apply(lambda x: np.sqrt(np.mean(np.sort(x**2)[:-3]))),
        )
    )
    r.index.name = "model"
    r = r.sort_values("rmse")
    r.to_csv(O / "reused-time.csv")
    print(r.head(10).round(5))
    print(r.sort_values("mae").head(5).round(5))


if __name__ == "__main__":
    select()
