"""Compare the public LInK mechanisms with another .npz on the same ABC data."""

from link_metric import *
import argparse, csv, hashlib, json


def paper_od(y, t):
    # Equation 13 on exactly the same aligned, trimmed curves as the released scorer.
    vals = []
    for z in (y, y[::-1]):
        idx = np.fft.ifft(np.fft.fft(z) * np.fft.fft(t).conj()).real.argmax()
        vals.append(np.mean(abs(np.roll(z, -idx) - t) ** 2))
    return TAU * min(vals)


def row(z, letter, task):
    t, cut, og = task
    y = full_solution(z, letter)
    cd, od, target, sc, rot = score(y, task)
    v = uniform(y)
    a, b = 0, N - 1
    if cut < N:
        v, a, b = trim(v, target)
    eq13 = paper_od(v / sc, target / sc) * og**2
    assert eq13 <= od + 1.0e-10
    return dict(
        CD=cd,
        OD=od,
        eq13=eq13,
        rotation=rot,
        start_equal_arc_idx=a,
        end_equal_arc_idx=b,
        nodes=len(z[letter + "_A"]),
    ), target


def aggregate(rows):
    stats = {}
    for group, test in [
        ("all", lambda r: True),
        ("closed", lambda r: r["cut"] == N),
        ("open", lambda r: r["cut"] < N),
    ]:
        rr = [r for r in rows if test(r)]
        if not rr:
            continue
        stats[group] = {}
        for metric in ("CD", "OD", "eq13"):
            d = {}
            for design in ("stored", "official", "novel"):
                key = design + "_" + metric
                if key not in rr[0]:
                    continue
                x = np.array([r[key] for r in rr])
                d[design + "_mean"] = float(x.mean())
                d[design + "_median"] = float(np.median(x))
                if design == "novel":
                    y = np.array([r["official_" + metric] for r in rr])
                    d.update(
                        wins=int((x < y - 1e-10).sum()),
                        ties=int((abs(x - y) <= 1e-10).sum()),
                        losses=int((x > y + 1e-10).sum()),
                        relative_drop=float(1 - x.mean() / y.mean()),
                    )
            stats[group][metric] = d
            print(
                group,
                metric,
                " ".join(k + "=" + f"{v:.8g}" for k, v in d.items() if not k.endswith("median")),
            )
    return stats


def evaluate(candidate=None, stem="scores", letters=ORDER):
    demo = SRC / "reference.npz"
    data = {"official": demo}
    if candidate is not None:
        data["novel"] = Path(candidate)
    archives = {k: np.load(v, allow_pickle=False) for k, v in data.items()}
    z = archives["official"]
    raw = z["targets"]
    assert "".join(z["letters"]) == ORDER
    rows = []
    for i, l in enumerate(ORDER):
        if l not in letters:
            continue
        task = prepare(raw[i])
        c, d, s = z["scores"][i]
        assert abs(s - task[-1]) < 1e-6
        r = dict(letter=l, cut=task[1], og_scale=task[-1], stored_CD=c, stored_OD=d)
        for k, archive in archives.items():
            details, tar = row(archive, l, task)
            r.update({k + "_" + field: val for field, val in details.items()})
            if k == "official":
                r["official_target_max_deviation"] = abs(tar - vec(z["aligned_targets"][i])).max()
                assert (
                    abs(np.exp(1j * details["rotation"]) - np.exp(1j * z[l + "_rotation"].item()))
                    < 1e-5
                )
        rows.append(r)
    stats = aggregate(rows)
    stats["letters"] = "".join(r["letter"] for r in rows)
    stats["sha256"] = {k: hashlib.sha256(v.read_bytes()).hexdigest() for k, v in data.items()}
    with open(ROOT / (stem + ".csv"), "w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (ROOT / (stem + ".json")).write_text(json.dumps(stats, indent=2) + "\n")
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("candidate", nargs="?", type=Path, default=ROOT.parent / "novel.npz")
    ap.add_argument("--official-only", action="store_true")
    ap.add_argument("--stem", default=None)
    ap.add_argument("--letters", default=ORDER)
    a = ap.parse_args()
    evaluate(
        None if a.official_only else a.candidate,
        a.stem or ("baseline" if a.official_only else "scores"),
        a.letters,
    )
