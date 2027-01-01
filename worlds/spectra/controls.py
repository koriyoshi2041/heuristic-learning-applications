"""Outside-library challenge. Targets are laboratory mineral/rock spectra, not mixtures with plants."""

from benchmark import static
from engine import *
from examples import mimic
import csv


def run():
    with (D / "controls.csv").open("w") as h, (D / "exceptions.csv").open("w") as j:
        o = csv.writer(h)
        v = csv.writer(j)
        o.writerow(["known", "tested", "bands_nm", "excluded", "total", "excluded_pct"])
        v.writerow(["known", "tested", "bands_nm", "sample", "minimum_max_error"])
        for known, tested in [
            (("UM",), ("EM", "ER")),
            (("UM",), ("ER",)),
            (("UM",), ("EM",)),
            (("UM", "EM"), ("ER",)),
            (("UM", "ER"), ("EM",)),
            (("UM", "EM", "ER"), ("EM", "ER")),
        ]:
            lib = A[select(*known)]
            t = select(*tested)
            for pair in [(690, 720), (700, 730), (700, 740)]:
                b = RED + pair
                key = ("+".join(known), "+".join(tested), "+".join(map(str, sorted(b))))
                flagged = static(A[t], b, library=lib)
                o.writerow([*key, flagged.sum(), len(flagged), round(100 * flagged.mean(), 3)])
                for i in np.r_[np.flatnonzero(flagged), np.flatnonzero(~flagged)[:3]]:
                    e = mimic(lib, A[t][i], b)[0]
                    assert (e > 0.005 + 1e-8) == flagged[i]
                    if flagged[i]:
                        v.writerow([*key, N[t][i], e])
                if "ER" in known and "EM" in known:
                    assert not flagged.any()


if __name__ == "__main__":
    run()
