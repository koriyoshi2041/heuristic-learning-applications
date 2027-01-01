"""Retrieve the article data for this case and verify SHA-256 before use."""

from pathlib import Path
from hashlib import sha256
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED

files = [
    (
        "code.zip",
        18697740,
        "code.zip",
        "36a2e5fd65d3c4c3ab52d65b535fc286853749fa00c99d23c9de1a19b3eef6b4",
    ),
    (
        "hyd.zip",
        13357002,
        "Hydrologic_data.zip",
        "0548ba81ffbfdfe18692d65f476f73c47e6fa668ce21726f04f6e0d54f2c5ce4",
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
    root = Path(__file__).resolve().parent
    with ZipFile(root / "code.zip") as src, ZipFile(
        root / "selected.zip", "w", ZIP_DEFLATED
    ) as out:
        for name in ("data-pinos-2018-2024-full-3Pa.csv", "eshtemoa/dat.txt"):
            member = "codeWRR-review/" + name
            out.writestr(member, src.read(member))
