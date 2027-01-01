"""Verify competing designs on both angle intervals from the reduced search sets."""

from collections import defaultdict
from pathlib import Path
from math import log10, gcd
from statistics import mean
import csv
from certify import F, D, deg, w, power, hpbw, power_coeffs, enclose


def rows(path):
    with Path(__file__).with_name(path).open() as f:
        return list(csv.DictReader(f))


def db(power):
    return 10 * log10(float(power))


def certify_window(results, rivals, limit):
    """Bound the winners throughout the interval, and eliminate every rival at its lower end."""
    mirror, asymmetric = results
    lower, upper = F(mirror["X_min"]), F(mirror["X_max"])
    bounds = {}
    mirror_id, asym_id = mirror["weights"], asymmetric["weights"]
    print(f"Sector edge {deg(upper):.4f}° to {deg(lower):.4f}°")
    for row in results:
        code = row["weights"]
        assert code in rivals and "0" not in code
        lo = enclose(w(code), lower)[0]
        hi = enclose(w(code), upper)[1]
        assert 0 < lo <= hi < F(limit, 10**6) ** 2
        bounds[code] = lo, hi
        assert all(abs(db(p) - float(row["peak_dB"])) < 1e-6 for p in [lo, hi])
        assert abs(db(D(code)) - float(row["directivity_dBi"])) < 1e-6
        assert all(abs(2 * deg(t) - float(row["hpbw_deg"])) < 1e-6 for t in hpbw(code))
        print(
            code,
            f"{db(hi):.4f} dB, {db(D(code)):.4f} dBi, HPBW {2*deg(hpbw(code)[0]):.4f}°",
        )
    assert mirror_id == mirror_id[::-1] and asym_id != asym_id[::-1]
    assert bounds[asym_id][1] < bounds[mirror_id][0]
    assert D(asym_id) > D(mirror_id) and hpbw(asym_id)[0] > hpbw(mirror_id)[1]
    pair_sums = [a + b for a, b in zip(w(asym_id)[:8], w(asym_id)[::-1])]
    assert max(pair_sums) > 7 * gcd(*pair_sums)
    for s in rivals:
        if s in {mirror_id, asym_id, asym_id[::-1]}:
            continue
        symmetric = s == s[::-1]
        if not symmetric and D(s) < D(mirror_id):
            continue
        cap = bounds[mirror_id if symmetric else asym_id][1]
        # A single rational sample can eliminate many candidates cheaply.
        if any(power(s, F(k, 100)) > cap for k in range(int(100 * lower), -1, -1)):
            continue
        assert enclose(w(s), lower)[0] > cap, s


def frontier(rivals):
    """Return the best peak subject to each directivity floor at X=0.93."""
    results = {}
    for s in rivals:
        if s > s[::-1]:
            continue
        a, b, _ = enclose(w(s), F(93, 100))
        results[s] = (a, b, D(s))
    actual = {}
    for s, (lo, hi, d) in results.items():
        if any(q < lo and e >= d for p, q, e in results.values()):
            continue
        assert hi < F(30100, 10**6) ** 2
        assert all(
            e < d or p > hi or power_coeffs(w(t)) == power_coeffs(w(s))
            for t, (p, q, e) in results.items()
        )
        actual[d] = round(db(hi), 4)
    assert actual == {
        F(350, 27): -30.4804,
        F(2178, 175): -30.7052,
        F(2048, 165): -31.3439,
        F(605, 51): -32.8881,
    }
    print("X = 0.93 frontier", actual)


def main():
    rivals = defaultdict(set)
    limits = {96: 43000, 90: 31000, 93: 30100}
    for row in rows("survivors.csv"):
        rad = int(row["X_percent"])
        assert int(row["field_threshold_ppm"]) == limits[rad]
        s = row["weights"]
        assert len(s) == 16 and max(w(s)) <= 7
        rivals[rad].add(s)
    assert {rad: len(g) for rad, g in rivals.items()} == {96: 173, 90: 276, 93: 11}
    assert all(s[::-1] in g for g in rivals.values() for s in g)
    nominal = rows("nominal.csv")
    trials = rows("paired.csv")
    for rad, n_win, delta in [
        (96, 327, -0.276829),
        (90, 262, 0.080658),
        (93, 376, -0.660062),
    ]:
        if rad == 93:
            frontier(rivals[rad])
            codes = ["1234567777654321", "0112345666654321"]
        else:
            group = [r for r in nominal if F(r["X_min"]) == F(rad, 100)]
            certify_window(group, rivals[rad], limits[rad])
            codes = [r["weights"] for r in group]
        pairs = [r for r in trials if F(r["x"]) == F(rad, 100)]
        assert [int(r["trial"]) for r in pairs] == list(range(512))
        assert all([r["mirror"], r["asymmetric"]] == codes for r in pairs)
        changes = [float(r["asymmetric_dB"]) - float(r["mirror_dB"]) for r in pairs]
        assert (
            sum(x < 0 for x in changes) == n_win and abs(mean(changes) - delta) < 1e-6
        )
        print(
            f"X={rad/100:.2f}: lower peak in {n_win}/512 trials, mean change {mean(changes):+.4f} dB"
        )
    print("OK")


if __name__ == "__main__":
    main()
