import numpy as np, re, json
from align import p
from pathlib import Path

G = re.compile(r"Game (\d+)\. There are (\d+) trials in this game.\n")
A = re.compile(
    r"You (are instructed to )?press (?:<<)?([A-Z])(?:>>)? and get an apple with size (\d+)\.0 centimeters\."
)


def parse(txt, limit):
    labels = "".join(re.search(r"labeled (.), (.), and (.)\.", txt).groups())
    games = G.split(txt)
    records = []
    for g in range(1, len(games), 3):
        moves = A.findall(games[g + 2])
        assert len(moves) == int(games[g + 1])
        # Instructions all precede freedom. Horizon follows from the visible length at the first free choice.
        s = [0] * 3
        n = [0] * 3
        m = [0] * 3
        last = [0] * 3
        free = [0] * 3
        prev = -1
        step = 0
        prevR = 0
        for i, (ins, a, r) in enumerate(moves):
            if not ins:
                records.append(
                    [
                        int(games[g]),
                        len(moves) - i,
                        step,
                        prev,
                        prevR,
                        *n,
                        *s,
                        *last,
                        *m,
                        *free,
                        labels.index(a),
                    ]
                )
                if len(records) == limit:
                    return records
                step += 1
                prev = labels.index(a)
                prevR = int(r)
                free[prev] += 1
            else:
                assert step == 0
            j = labels.index(a)
            s[j] += int(r)
            n[j] += 1
            last[j] = int(r)
            m[j] = max(m[j], int(r))
    assert len(records) == limit
    return records


if __name__ == "__main__":
    lens = np.loadtxt("counts.csv", delimiter=",", dtype=int)[:, 3]
    with p.open() as f:
        x = np.array(
            [
                row
                for line, L in zip(f, lens)
                for row in parse(json.loads(line)["text"], L)
            ],
            dtype=np.int16,
        )
    print(x.shape, lens.sum(), x[:4])
    np.save("raw.npy", x)
