import first, learned, axelrod as a, numpy as np, csv
from rule import choose as old


class New(first.Probe):
    name = "Repair"

    def strategy(self, opponent):
        if self.history:
            self.me.append(int(self.history[-1] == first.D))
            self.them.append(int(opponent.history[-1] == first.D))
        return first.D if learned.choose(self.me, self.them, self.mode) else first.C


def run():
    field = [
        s
        for s in a.short_run_time_strategies
        if s not in a.axelrod_first_strategies and "axelrod_second" not in s.__module__
    ]
    with open("modern.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(
            ["opponent", "seed", "TFT", "v1", "v2", "v2_no_learning", "v2_no_repair"]
        )
        for index, op in enumerate(field):
            for k in range(5):
                seed = 800000 + index * 100 + k
                vals = [
                    first.pair(p, op(), seed)[0]
                    for p in [a.TitForTat(), first.Probe(), New(), New(4), New(5)]
                ]
                w.writerow([str(op()), seed, *vals])
            f.flush()


if __name__ == "__main__":
    run()
