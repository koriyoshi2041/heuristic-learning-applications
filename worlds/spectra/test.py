from batch import *
from examples import labels
import csv, json

choices = json.loads((D / "choices.json").read_text())


def compare():
    outcomes = {"spectrum": N[select("EV")]}
    for name, b in choices.items():
        if name == "all":
            continue
        plants = A[select("EV")]
        m = A[EXT]
        rates, count = many(m, plants, b)
        for i in [1, 53, 361]:
            truth = fit(m, plants[i], b)[0]
            assert abs(truth - rates[i]) < 1e-6
        print(name, count, np.round(np.quantile(rates, [0, 0.1, 0.5, 0.9, 1]), 6), flush=True)
        outcomes[name] = rates
    with (D / "transfer.csv").open("w") as h:
        w = csv.writer(h)
        w.writerow(outcomes)
        w.writerows(zip(*outcomes.values()))
    for name, s in list(outcomes.items())[1:]:
        p = outcomes["pair"]
        print(
            "pair win/loss/tie against",
            name,
            (p + 1e-6 < s).sum(),
            (p > s + 1e-6).sum(),
            (np.abs(p - s) <= 1e-6).sum(),
        )


def details():
    configs = {
        **choices,
        "690": RED + (690,),
        "720": RED + (720,),
        "750": RED + (750,),
        "460": RED + (460,),
        "drop850": (670, 690, 720),
    }
    reports = {}
    for g, mask in [("original", DEV), ("extended", EXT)]:
        m = A[mask]
        n = N[mask]
        for name, b in configs.items():
            f, l, r = fit(m, MAPLE, b)
            u, w = score(m, MAPLE, b, certificate=True)
            assert abs(f - u) < 1e-6
            y = m[:, ix(b)] @ w
            den = MAPLE[ix(b)] @ w - y.min()
            bound = min(1.0, (np.ptp(y) + 0.005 * abs(w).sum()) / den) if den > 0 else 1.0
            assert abs(bound - f) < 1e-6
            print(g, name, round(f, 6), flush=True)
            reports[g + "_" + name] = dict(
                channels=b,
                maple=f,
                left=labels(n, l),
                right=labels(n, r),
                fake=(l @ m).tolist(),
                true=(r @ m + f * MAPLE).tolist(),
                weights=w.tolist(),
                bound=bound,
            )
    (D / "audit.json").write_text(json.dumps(reports, indent=1) + "\n")


def ablate():
    with (D / "ablate.csv").open("w") as h:
        t = csv.writer(h)
        t.writerow(["background", "eps", "method", "hidden"])
        for title, sel in [
            ("original", DEV),
            ("expanded", EXT),
            ("drop-lazurite", EXT & np.array(["Lazurite" not in n for n in N])),
            ("drop-sulfides", EXT & np.array(["mineral.sulfide" not in n for n in N])),
            ("rocks", select("ER")),
            ("rocks+soil", select("ER", "ES")),
        ]:
            for name in ("anchors", "RGB-NIR", "edge", "largest-gap", "refit", "pair", "all"):
                b = choices[name]
                for eps in (
                    [0, 0.002, 0.005, 0.01, 0.02]
                    if title in ("original", "expanded") and name != "all"
                    else [0.005]
                ):
                    t.writerow([title, eps, name, score(A[sel], MAPLE, b, eps)])


if __name__ == "__main__":
    compare()
    details()
    ablate()
