"""Additional experiment after the main run. Freeze all parameters on experiment 2."""

from market import ROOT, DEV, counts, features, predict, fit, load, norm, tv, write
from fetch import read
import argparse, csv, numpy as np


def fetch():
    tables = [read((3, w)) for w in (1, 2, 3)]
    assert sum(len(a[-1]) for a in tables[:2]) == 2040 and len(tables[-1][-1]) == 1691
    write(
        "orders_shift.csv",
        [
            dict(
                world=w,
                source=file,
                sha256=h,
                song_indices_in_order=" ".join(map(str, events)),
            )
            for v, w, file, h, events in tables
        ],
    )


def evaluate():
    dev = load(DEV + (9,))
    p = fit(dev)[2]

    # Rank-only baseline calibrated without experiment 3.
    def err(a):
        return np.mean(
            [
                tv(
                    predict(features(dev, 2, w, dev[2, w][:100]), "rank", (a, 0, 0)),
                    counts(dev[2, w][100:600]),
                )
                for w in DEV
            ]
        )

    alpha = min(np.arange(0, 1.51, 0.25), key=err)
    p["rank_only"] = [alpha, 0, 0]
    with (ROOT / "orders_shift.csv").open() as f:
        new = {
            int(t["world"]): np.fromstring(
                t["song_indices_in_order"], dtype=int, sep=" "
            )
            for t in csv.DictReader(f)
        }
    rows = []
    for source in ["old_only", "new_control"]:
        history = dict(dev)
        if source == "new_control":
            history[2, 9] = new[3]
        for w in (1, 2):
            f = features(history, 2, None, new[w][:100])
            y = counts(new[w][100:600])
            assert y.sum() == 500
            rows.append(
                dict(
                    source=source,
                    world=w,
                    rank_only_exp=alpha,
                    **{k: round(tv(predict(f, k, v), y), 6) for k, v in p.items()},
                )
            )
    write("shift.csv", rows)
    print((ROOT / "shift.csv").read_text())


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--fetch", action="store_true")
    if a.parse_args().fetch:
        fetch()
    evaluate()
