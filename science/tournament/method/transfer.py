import numpy as np, csv
from conservative import choose
from learned import choose as b
from rule import choose as a


def vs(choice, p, u):
    x = []
    y = []
    s = 0
    for z in u:
        i = choice(x, y)
        j = int(z > p[2 * y[-1] + x[-1]]) if y else 0
        s += ((3, 0), (5, 1))[i][j]
        x.append(i)
        y.append(j)
    return s


rng = np.random.default_rng(440105)
with open("transfer.csv", "w") as f:
    w = csv.writer(f)
    w.writerow(["pCC", "pCD", "pDC", "pDD", "TFT", "first", "second", "conservative"])
    for p in rng.random((1000, 4)):
        u = rng.random(200)
        w.writerow(
            [
                *p,
                *[
                    vs(rule, p, u)
                    for rule in [lambda x, y: y[-1] if y else 0, a, b, choose]
                ],
            ]
        )
