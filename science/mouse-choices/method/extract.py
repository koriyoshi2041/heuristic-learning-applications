"""Convert only the documented 2019 imaging behaviour table to a portable format."""

import csv, hashlib, io, pickle, struct, zlib
from pathlib import Path
import numpy as np


def extract(path):
    # Read ZIP local records directly so 71 kB from the server suffice.
    with open(path, "rb") as f:
        for _ in range(2):
            sig, v, flag, mode, t, d, crc, n, p, m, l = struct.unpack(
                "<IHHHHHIIIHH", f.read(30)
            )
            assert sig == 0x04034B50 and mode == 8 and flag == 0
            name = f.read(m).decode()
            f.read(l)
            raw = f.read(n)
    assert name == "hattori_datasets_behavior/all_behavior_df.pkl"
    contents = zlib.decompress(raw, -15)
    assert len(contents) == p and zlib.crc32(contents) == crc
    return contents


class Container:
    def __init__(self, *args):
        self.args = args

    def __setstate__(self, state):
        self.state = state


class Restricted(pickle.Unpickler):
    def find_class(self, module, cls):
        if module.startswith("pandas."):
            return Container
        return {
            ("numpy.core.multiarray", "_reconstruct"): np._core.multiarray._reconstruct,
            ("numpy", "ndarray"): np.ndarray,
            ("numpy", "dtype"): lambda name, a=0, c=0: np.dtype(
                name, align=bool(a), copy=bool(c)
            ),
            ("builtins", "slice"): slice,
        }[module, cls]


if __name__ == "__main__":
    import sys

    source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("table.zip-prefix")
    contents = extract(source)
    assert (
        hashlib.sha256(contents).hexdigest()
        == "dc2ef493948bafbea1c14941956b57b9947e6667dbac02cb2c6ece0a8a6eb856"
    )
    data = Restricted(io.BytesIO(contents)).load().state["_data"].state
    assert list(data[0][0].args[1]["data"]) == ["Mouse", "Date", "Area", "a", "R"]
    table = data[1][0].T
    assert len({(m, d) for m, d, _, a, r in table}) == len(table)
    with open("observations.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["mouse", "date", "choices", "rewards"])
        for m, d, _, a, r in table:
            assert a.shape == r.shape and a.ndim == 1
            assert set(a) <= {1, 2, 3, 4} and set(r) <= {0, 1}
            writer.writerow([m, d, "".join(map(str, a)), "".join(map(str, r))])
