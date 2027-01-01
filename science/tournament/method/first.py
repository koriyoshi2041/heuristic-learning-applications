import axelrod as ax
from rule import choose
import numpy as np, csv, sys

C, D = ax.Action.C, ax.Action.D


class Probe(ax.Player):
    name = "Probe"
    classifier = {
        "memory_depth": float("inf"),
        "stochastic": False,
        "long_run_time": False,
        "inspects_source": False,
        "manipulates_source": False,
        "manipulates_state": False,
    }

    def __init__(self, mode=0):
        super().__init__()
        self.mode = mode
        self.me = []
        self.them = []

    def strategy(self, opponent):
        if self.history:
            self.me.append(int(self.history[-1] == D))
            self.them.append(int(opponent.history[-1] == D))
        return D if choose(self.me, self.them, self.mode) else C


def pair(p, q, seed):
    game = ax.Match((p, q.clone()), turns=200, seed=seed)
    game.play()
    return game.final_score()


def run(develop):
    field = [x() for x in ax.axelrod_first_strategies]
    if develop:
        with open("first_dev.csv", "w") as f:
            w = csv.writer(f)
            w.writerow(
                [
                    "opponent",
                    "TFT",
                    "Probe",
                    "TTFT",
                    "without_learning",
                    "without_repair",
                ]
            )
            scores = []
            for i, q in enumerate(field):
                a = [
                    np.mean([pair(p, q, 1000 + i * 20 + s)[0] for s in range(8)])
                    for p in [ax.TitForTat(), Probe(), Probe(2), Probe(4), Probe(5)]
                ]
                print(q, a, flush=True)
                w.writerow([str(q), *a])
                scores.append(a)
            print("average", np.mean(scores, axis=0))
    else:
        field += [Probe()]
        n = len(field)
        with open("first_scores.csv", "w") as f:
            w = csv.writer(f)
            w.writerow(["seed", "strategy", "original", "augmented"])
            for rep in range(30):
                M = np.zeros((n, n))
                for i in range(n):
                    for j in range(i, n):
                        for trial in range(5):
                            u, v = pair(
                                field[i],
                                field[j],
                                50000 + 10000 * rep + i * 200 + j * 5 + trial,
                            )
                            if i == j:
                                M[i, i] += (u + v) / 10
                            else:
                                M[i, j] += u / 5
                                M[j, i] += v / 5
                for k, p in enumerate(field):
                    w.writerow([rep, str(p), M[k, :-1].mean(), M[k].mean()])
                f.flush()
                if rep == 0:
                    np.savetxt("first_example.csv", M, delimiter=",")
                print(
                    rep,
                    np.argsort(-M.mean(1))[:4],
                    M[0].mean(),
                    M[-1].mean(),
                    flush=True,
                )


if __name__ == "__main__":
    run("dev" in sys.argv)
