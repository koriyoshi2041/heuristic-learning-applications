"""Retrieve the article data for this case and verify SHA-256 before use."""

from pathlib import Path
from hashlib import sha256
import subprocess


files = [
    (
        "data.zip",
        16021332,
        "1_settling_data.zip",
        "45cd0dcaca55a9cdc53b75af47047014b03815843166d5ae9d068d81b5c80c75",
    ),
    (
        "drag.zip",
        16021332,
        "2_drag_coefficients.zip",
        "8e2f91ff8677ed245fa3bdc2be08db9f28895a2de94e586542df4349c0fed140",
    ),
]


def retrieve(name, record, remote, digest):
    dest = Path(__file__).with_name(name)
    if dest.is_file():
        if sha256(dest.read_bytes()).hexdigest() != digest:
            raise ValueError(
                f"Unexpected contents in {name}. Keep the local copy and use a fresh working directory."
            )
        return
    tmp = dest.with_suffix(".zip.part")
    try:
        url = f"https://zenodo.org/records/{record}/files/{remote}?download=1"
        subprocess.run(
            ["curl", "-fsSL", "--retry", "3", url, "-o", str(tmp)], check=True
        )
        if sha256(tmp.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch for {name}")
        tmp.replace(dest)
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    for args in files:
        retrieve(*args)
        print(args[0], "verified")
