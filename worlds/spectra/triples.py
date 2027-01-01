"""Certify existence or impossibility for every triple by reusing each successful fit wherever valid."""

from omission import *


def run():
    W = np.vstack([m, A[select("UV", "EV")]])
    cand = valid(B)
    ps = np.array([p for p in itertools.combinations(cand, 3) if min(np.diff(p)) >= 20])
    print("triples", len(ps), flush=True)
    keep = np.arange(len(ps))
    weights = []
    reasons = []
    # Perkin is easier to fit in both tests. One construction suffices to disqualify a triple.
    for k in [1, 0]:
        remain = keep.copy()
        bad = []
        while len(remain):
            p = tuple(int(i) for i in ps[remain[0]])
            e, x = mimic(W, V[k], B + p)
            if e > 0.005 + 1e-8:
                bad.append(remain[0])
                remain = remain[1:]
            else:
                used = np.where(x > 1e-11)[0]
                a = x[used]
                assert np.min(a) > 0 and abs(a.sum() - 1) < 1e-7
                z = np.abs(a @ W[used] - V[k])
                assert z[ix(B)].max() <= 0.005 + 1e-8
                ok = (z[ix(ps[remain])] <= 0.005 + 1e-8).all(1)
                assert ok[0]
                weights.append([k, used.tolist(), a.tolist(), int(ok.sum())])
                remain = remain[~ok]
            if (len(weights) + len(bad)) % 100 == 0:
                print(k, len(remain), len(weights), len(bad), flush=True)
        keep = np.array(bad, dtype=int)
        print("remaining", len(keep), ps[keep[:4]], len(weights), flush=True)
        if not len(keep):
            break
    (D / "triple_witnesses.json").write_text(
        json.dumps({"fits": weights, "both_excluded": ps[keep].tolist()})
    )
    covered = np.zeros(len(ps), dtype=bool)
    for k, inds, a, _ in weights:
        z = np.abs(np.array(a) @ W[inds] - V[k])
        assert z[ix(B)].max() <= 0.005 + 1e-8
        covered |= (z[ix(ps)] <= 0.005 + 1e-8).all(1)
    assert np.array_equal(np.where(~covered)[0], keep)


if __name__ == "__main__":
    run()
