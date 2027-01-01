from challenge import *
from collections import Counter


def prior(texts):
    c = Counter()
    for text in texts:
        for p, entries in games(text):
            for prev, (a, b, r, q) in zip([None] + entries, entries):
                if prev is None:
                    continue
                c[p, prev, a] += 1
    return c


def table(text, c, ablate=""):
    out = []
    for p, entries in games(text):
        prev = None
        history = []
        rows = []
        for a, b, r, q in entries:
            if prev is None:
                base = 0.5
            else:
                base = (c[p, prev, 1] + 2) / (c[p, prev, 0] + c[p, prev, 1] + 4)
            z0 = np.log(base / (1 - base))
            if ablate == "table":
                prob = np.array([base])
            else:
                tendency = sum(2 * u - 1 for u in history) / (1 + len(history))
                last = 2 * history[-1] - 1 if history else 0.0
                z = np.array(
                    [
                        z0 + i * tendency + j * last
                        for i in [0.0, 1.0, 2.5]
                        for j in [-0.75, 0.0, 0.75]
                    ]
                )
                prob = 0.01 + 0.98 / (1 + np.exp(-z))
            rows.append((np.stack([1 - prob, prob], 1), a))
            prev = (a, b, r, q)
            history.append(a)
        out.extend(replay(rows))
    return np.array(out)


if __name__ == "__main__":
    data = records("akata")[:40]
    for a in ["", "table"]:
        print(
            a,
            np.concatenate(
                [
                    table(t, prior(data[:j] + data[j + 1 :]), a)
                    for j, t in enumerate(data)
                ]
            ).mean(),
        )
