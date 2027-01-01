"""Build on two red/NIR anchors. Test a failure, then search for independent leverage."""

from engine import *
import itertools, csv, json


def run():
    m = A[DEV]
    v = MAPLE
    b = RED

    def best(b):
        return min((score(m, v, b + (j,)), j) for j in valid(b))

    for trial in ["largest-gap", "refit"]:
        b = RED
        for step in range(3):
            a, l, r = fit(m, v, b)
            print(
                trial,
                b,
                round(a, 6),
                [(str(N[DEV][j]), round(float(l[j]), 3)) for j in np.where(l > 1e-5)[0]],
                flush=True,
            )
            if step < 2:
                b += (hardest(m, v, b) if trial == "largest-gap" else best(b)[1],)
        if trial == "largest-gap":
            residual = b
        else:
            greedy = b
    pairs = [
        (score(m, v, RED + (i, j)), i, j)
        for i, j in itertools.combinations(valid(RED), 2)
        if j - i >= 20
    ]
    pairs.sort()
    print("pairs", pairs[:10], flush=True)
    with (D / "pairs.csv").open("w") as h:
        w = csv.writer(h)
        w.writerow(["hidden", "nm1", "nm2"])
        w.writerows(pairs)
    a, i, j = pairs[0]
    choices = {
        "anchors": RED,
        "RGB-NIR": (470, 550, 670, 850),
        "edge": (670, 710, 740, 850),
        "green-edge": (550, 670, 750, 850),
        "largest-gap": residual,
        "refit": greedy,
        "pair": RED + (i, j),
        "all": list(map(int, X)),
    }
    (D / "choices.json").write_text(json.dumps(choices, indent=2) + "\n")
    for name, b in choices.items():
        f, w = score(m, v, b, certificate=True)
        print(
            name,
            b[:4],
            round(f, 6),
            [(i, round(float(u), 4)) for i, u in zip(b, w) if abs(u) > 1e-7],
            flush=True,
        )


if __name__ == "__main__":
    run()
