from other import *
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.ensemble import HistGradientBoostingClassifier


def examples(t):
    memory = []
    out = []
    for k, part in enumerate(t.split("The game is ")[1:]):
        pay = re.findall(
            r"If you choose (.) and the other player chooses (.), you win (\d+) points",
            part,
        )
        assert len(pay) == 4
        letters = (pay[0][0], pay[-1][0])
        dilemma = "Prisoner" in part
        rewards = {(letters.index(a), int(r)): letters.index(b) for a, b, r in pay}
        assert len(rewards) == 4
        seq = re.findall(
            r"you press \[HUMAN_RESPONSE\](.)\[\/HUMAN_RESPONSE\]. You won (\d+) points",
            part,
        )
        assert len(seq) == 10
        aa = []
        bb = []
        points = []
        for i, (a, r) in enumerate(seq):

            def last(y, n=1):
                return 2 * y[-n] - 1 if len(y) >= n else 0

            def avg(y):
                return sum(2 * v - 1 for v in y) / (1 + len(y))

            own = last(aa)
            opp = last(bb)
            lose = bool(points and points[-1] == 0)
            win = bool(points and points[-1] >= 7)
            switches = sum(j != l for j, l in zip(aa[1:], aa))
            run = 0
            for z in aa[::-1]:
                if z != aa[-1]:
                    break
                run += 1
            util = [
                own,
                opp,
                last(aa, 2),
                last(bb, 2),
                avg(aa),
                avg(bb),
                own * lose,
                own * win,
                win,
                lose,
                (points[-1] if points else 0) / 10,
                run * own * 0.25,
                switches * 0.25,
                own * (i > 0 and switches == 0),
                avg(memory),
                i * 0.1,
                k,
                i == 9,
                i == 0,
                last(aa, 3),
                last(bb, 3),
                own * last(aa, 2) * opp,
                own * avg(aa),
                letters[0] < letters[1],
                avg([int(v >= 7) for v in points]),
            ]
            h = np.array(util, dtype=float)
            features = np.r_[dilemma, h, h * dilemma]
            y = letters.index(a)
            out.append((features, y))
            aa.append(y)
            bb.append(rewards.get((y, int(r)), 0.5))
            points.append(int(r))
        memory.extend(aa)
    return out


def data(train):
    records = read("akata_2025_playing", train)
    z = [a for t in records for a in examples(t)]
    x, y = zip(*z)
    assert len(x) == len(records) * 20
    return np.array(x), np.array(y)


def models():
    return [LogisticRegression(C=c, max_iter=1000) for c in (0.01, 0.05, 0.25, 1)] + [
        HistGradientBoostingClassifier(
            max_leaf_nodes=l,
            max_iter=n,
            learning_rate=0.07,
            l2_regularization=2,
            random_state=13,
        )
        for l, n in [(7, 55), (11, 85), (17, 110)]
    ]


def loss(y, v):
    return -np.log(np.where(y[:, None] == 1, v, 1 - v).clip(1e-8))


def crossval():
    x, y = data(True)
    v = np.zeros((len(x), len(models())))
    for train, test in GroupKFold(n_splits=8).split(x, y, np.arange(len(y)) // 20):
        for k, m in enumerate(models()):
            v[test, k] = m.fit(x[train], y[train]).predict_proba(x[test])[:, 1]
    print("conditioned", np.round(loss(y, v).mean(0), 6))
    print("pool", loss(y, v.mean(1, keepdims=True)).mean())
    np.savez("game_dev.npz", x=x, y=y, v=v)


if __name__ == "__main__":
    crossval()
