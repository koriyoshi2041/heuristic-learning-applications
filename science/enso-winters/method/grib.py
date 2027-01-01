"""Read NCEP GODAS GRIB1 simple-packed monthly potential-temperature levels."""

from pathlib import Path
import numpy as np


def u(s):
    return int.from_bytes(s, "big")


def signed(s):
    return (-1 if s[0] & 128 else 1) * (u(s) & ((1 << (8 * len(s) - 1)) - 1))


def ibm(s):
    return (-1 if s[0] & 128 else 1) * 16.0 ** ((s[0] & 127) - 64) * u(s[1:]) / (2**24)


def load_grib(path):
    raw = Path(path).read_bytes()
    pos = 0
    F = []
    depth = []
    for level in range(26):
        n = u(raw[pos + 4 : pos + 7])
        b = raw[pos : pos + n]
        pos += n
        assert b[:4] == b"GRIB" and b[7] == 1 and b[-4:] == b"7777"
        a = 8
        p = b[a : a + u(b[a : a + 3])]
        a += len(p)
        assert p[7] == 192 and p[8:10] == bytes([13, 160])
        depth.append(u(p[10:12]))
        scale = signed(p[26:28])
        date = ((p[24] - 1) * 100 + p[12]) * 100 + p[13]
        g = b[a : a + u(b[a : a + 3])]
        a += len(g)
        assert (
            u(g[6:8]) == 360
            and u(g[8:10]) == 418
            and signed(g[10:13]) == -74500
            and g[27] == 64
        )
        z = b[a : a + u(b[a : a + 3])]
        a += len(z)
        valid = np.unpackbits(np.frombuffer(z, dtype="u1", offset=6))[
            : 360 * 418
        ].astype(bool)
        d = b[a : a + u(b[a : a + 3])]
        assert d[3] >> 4 == 0
        shift = signed(d[4:6])
        ref = ibm(d[6:10])
        bits = d[10]
        nz = valid.sum()
        if bits == 16:
            v = np.frombuffer(d, dtype=">u2", offset=11, count=nz)
        else:
            a = np.unpackbits(np.frombuffer(d, dtype="u1", offset=11))[
                : nz * bits
            ].reshape(nz, bits)
            v = a @ (1 << np.arange(bits - 1, -1, -1))
        x = np.full(len(valid), np.nan, dtype="f4")
        x[valid] = (ref + v.astype(float) * (2.0**shift)) * (10.0 ** (-scale)) - 273.15
        F.append(x.reshape(418, 360))
    assert depth == list(range(5, 226, 10)) + [238, 262, 303]
    assert np.nanmin(F) > -6 and np.nanmax(F) < 40
    return date, np.array(F)


def reduce(f):
    # Thickness weights to exactly 300m. Model levels are 10m to 230m, 15, 33, 52m next.
    weights = np.array([10] * 23 + [15, 33, 22], dtype="f4")[:, None, None]
    h = np.nansum(f * weights, axis=0) / np.maximum(
        1, np.sum(np.isfinite(f) * weights, axis=0)
    )
    h[~np.isfinite(f[0])] = np.nan
    x = np.stack([f[0], h])
    # 5 by 5 degree cells centred on the historical grid
    lat = np.linspace(-74.5, 64.5, 418)
    lon = np.arange(360) + 0.5
    ii = (np.abs(np.arange(-55, 61, 5)[:, None] - lat[None]) < 2.5 - 1e-6).astype("f4")
    jj = (
        np.abs((np.arange(0, 360, 5)[:, None] - lon[None] + 180) % 360 - 180) <= 2.5
    ).astype("f4")
    # Split the boundary grid cells equally.
    jj *= np.where(
        np.abs((np.arange(0, 360, 5)[:, None] - lon[None] + 180) % 360 - 180) == 2.5,
        0.5,
        1.0,
    )
    den = ii @ np.isfinite(x).astype("f4") @ jj.T
    return (ii @ np.nan_to_num(x) @ jj.T) / np.where(den > 0.1, den, np.nan)


if __name__ == "__main__":
    from base import field

    a = field("GODAS")[0]
    for p in sorted(Path("godas").glob("20*.grb")):
        tm, F = load_grib(p)
        assert str(tm) == p.stem
        z = reduce(F)
        print(
            tm,
            np.nanpercentile(F, [0, 10, 90, 100]).round(2),
            np.nanmean(z, axis=(1, 2)).round(2),
            flush=True,
        )
