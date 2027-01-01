"""Convert a local copy of the mission table to the calibrated input for this case."""

import csv
import hashlib
import sys
from pathlib import Path


def extract(table):
    raw = Path(table).read_bytes()
    assert (
        hashlib.sha256(raw).hexdigest()
        == "7a838774761eadfee77a779fad95a579b0d220c714f5682a131bbc01bb8685c8"
    )
    rows = [line.split() for line in raw.splitlines()]
    assert len(rows) == 512 and all(
        len(r) == 6 and int(r[3]) == i for i, r in enumerate(rows, 1)
    )
    assert all(
        abs(float(b[0]) - float(a[0]) - 1e-4) < 1e-8 for a, b in zip(rows, rows[1:])
    )
    contact = next(int(r[3]) for r in rows if int(r[4]))
    assert contact == 47
    with Path(__file__).with_name("profile.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["sample", "counts", "depth_mm", "force_N"])
        # Two extra samples at both edges are used for the five-point median.
        for r in rows[68:159]:
            i, n = int(r[3]), int(r[4])
            writer.writerow([i, n, f"{(i-contact)*.46:.2f}", f"{n*2.054:.3f}"])


if __name__ == "__main__":
    extract(sys.argv[1])
