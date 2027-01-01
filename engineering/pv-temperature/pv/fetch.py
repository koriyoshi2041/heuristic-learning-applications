"""Fetch the seven EPRI SSRC archives and verify the exact bytes used here."""

from pathlib import Path
from hashlib import sha256
import subprocess, sys

revision = "96a40ee82bbe25f580f186f2ac99368e8a2e42bf"
expected = {
    "SSRC02.zip": "79569e5c6c5a5aa26c0552ccae2a9b4c94200cf4d5ea0a6ef4d1bb078d69a7e0",
    "SSRC03.zip": "cfd822e6f65c5c8e995ddfc47020f6ab6399550702491d40566cefbde2598188",
    "SSRC04.zip": "2fea559bf0a15a8a4b384c3680e362cbb566055c7700123a970eafe673327e57",
    "SSRC05.zip": "42fa08c0e1c2e5d139e365fbc61718d2cd19124141a6ef3f0444659fbc27a455",
    "SSRC06.zip": "81507aeb92515aa302e310834605758915776ba69a262bd38c3220f2111cf77b",
    "SSRC07.zip": "0e2f5437dd1c1d5faac3752e8b5594544a4a37a16ad8fb7c04a844d8658ff1c4",
    "SSRC09.zip": "530e6a2bae860395d20f69ca00a6ca01b059404e1647e8b3ac3e6cc130fed274",
}


def download(name):
    target = Path(name)
    if target.exists():
        if sha256(target.read_bytes()).hexdigest() != expected[name]:
            raise ValueError(
                f"Unexpected contents in {name}. Keep the local copy and use a fresh working directory."
            )
        return
    tmp = target.with_suffix(".zip.part")
    try:
        url = f"https://raw.githubusercontent.com/epri-dev/PV-Subhourly-Clipping/{revision}/{name}"
        subprocess.run(
            ["curl", "-fLsS", "--retry", "3", url, "-o", str(tmp)], check=True
        )
        if sha256(tmp.read_bytes()).hexdigest() != expected[name]:
            raise ValueError(f"Archive checksum mismatch for {name}")
        tmp.replace(target)
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    names = [f"SSRC{int(x):02d}.zip" for x in sys.argv[1:]] or list(expected)
    for name in names:
        download(name)
        print(name, "verified")
