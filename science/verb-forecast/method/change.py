from earlier import *


def shifts(V):
    out = {}
    for n in [4, 6, 8, 10]:
        r = V[:, -n:]
        x = np.arange(n) - (n - 1) / 2
        for floor in [0.01, 0.03]:
            v = logit(np.clip(r, floor, 1 - floor))
            s = v @ x / (x @ x)
            start = logit(np.clip(r[:, -1], 1e-7, 1 - 1e-7))
            h = np.arange(1, 7)
            last = v[:, -1] - v[:, -2]
            recent = v[:, -1] - v[:, -3]
            step = np.diff(v, axis=1)
            fidelity = abs(v[:, -1] - v[:, 0]) / np.maximum(abs(step).sum(1), 1e-9)
            for key, w in [
                ("path", fidelity),
                ("reversal", np.clip(last / (s + 1e-12) * 2, 0, 1)),
                ("two", np.clip(recent / (s + 1e-12), 0, 1)),
            ]:
                for threshold in [0, 0.10, 0.20]:
                    gate = np.clip((abs(s) - threshold) / 0.2, 0, 1)
                    for level in [0, 0.5, 1]:
                        vel = s * (1 - gate + w * gate) * (1 - level * (1 - fidelity))
                        for cap in [0.2, 0.4]:
                            y = expit(
                                start[:, None] + h * np.clip(vel, -cap, cap)[:, None]
                            )
                            out[f"{n}_{floor}_{key}_{threshold}_{level}_{cap}"] = (
                                y.mean(1)
                            )
    return pd.DataFrame(out)


def dev():
    rows = []
    for corpus in ["US", "GB", "fiction", "early"]:
        for code in ["books", "gray"]:
            for st in [0, 6] if corpus == "early" else [0, 3]:
                if corpus == "early":
                    I, F, names = early(code, st)
                    offset = 0
                else:
                    if corpus == "fiction":
                        I, F, names = fictiondata(code)
                    elif code == "books":
                        I, F, names = bookdata(corpus)
                    else:
                        I, F, names = books(corpus)
                    offset = st
                t = shifts(I[:, offset : offset + 10])
                e = t.subtract(I[:, offset + 10 : offset + 16].mean(1), axis=0)
                e["source"] = corpus + str(st)
                rows.append(e)
    e = pd.concat(rows, ignore_index=True)
    q = e.drop(columns=["source"]).pow(2).groupby(e.source).mean().T ** 0.5
    q["rmse"] = np.sqrt((q**2).mean(1))
    q["mae"] = e.drop(columns=["source"]).abs().mean()
    q.sort_values("rmse", inplace=True)
    q.to_csv(O / "shift-dev.csv")
    print(q.head(5).round(4).to_string())


if __name__ == "__main__":
    dev()
