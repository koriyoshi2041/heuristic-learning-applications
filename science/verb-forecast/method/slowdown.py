from books import *


def physical(V):
    results = {}
    for floor in [0.001, 0.01, 0.05, "raw"]:
        v = logit((V + floor) / (1 + 2 * floor)) if floor != "raw" else V
        d = np.diff(v, axis=1)
        for w in [3, 4, 5, 6]:
            x = np.arange(w) - (w - 1) / 2
            vel = v[:, -w:] @ x / (x @ x)
            last = d[:, -1]
            # A sudden reversal or slowdown in the last observed decade breaks linear extrapolation.
            frac = last / (vel + 1e-12)
            for rule in ["plain", "direction", "slowdown", "damp", "reversal"]:
                r = {
                    "plain": vel,
                    "direction": vel * (frac > 0),
                    "slowdown": vel * np.clip(frac * 2, 0, 1),
                    "damp": vel * np.clip(frac, 0, 1),
                    "reversal": np.where(
                        frac < 0, last, np.where(frac < 0.4, last * 1.5, vel)
                    ),
                }[rule]
                for scale in [0.7, 1.0, 1.3, 1.6]:
                    for mode in ["instant", "mean"]:
                        if mode == "instant":
                            z = (
                                v[:, -1:]
                                + np.arange(1, 7)[None, :] * r[:, None] * scale
                            )
                        else:
                            z = (
                                v[:, -2:].mean(1)[:, None]
                                + (np.arange(1, 7) + 0.5)[None, :] * r[:, None] * scale
                            )
                        p = expit(z) * (1 + 2 * floor) - floor if floor != "raw" else z
                        results[f"{floor}/{w}/{rule}/{scale}/{mode}"] = np.clip(
                            p, 0, 1
                        ).mean(1)
    return pd.DataFrame(results)


def select():
    stats = []
    for tag in ["US", "GB"]:
        I, F, names = bookdata(tag)
        for i in [0, 3]:
            p = physical(I[:, i : i + 10])
            y = I[:, i + 10 : i + 16].mean(1)
            stat = p.subtract(y, axis=0).pow(2).mean() ** 0.5
            stat.name = tag + str(1930 + 10 * i)
            stats.append(stat)
    tab = pd.concat(stats, axis=1)
    tab["pooled"] = (tab.pow(2).mean(axis=1)) ** 0.5
    tab.sort_values("pooled", inplace=True)
    tab.index.name = "model"
    tab.to_csv(O / "slow-dev.csv")
    print(tab.head(8).round(4))
    print(tab[tab.index.str.contains("/plain/")].head(3).round(4))


if __name__ == "__main__":
    select()
