import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
from depth import *
from evaluate import effectiveness
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.special import expit


def read(name):
    if (D / "small" / (name + ".npz")).exists():
        return load(name)
    with np.load(root / "new" / (name + ".npz")) as b:
        return pd.DataFrame({k: b[k] for k in b})


def loc(df):
    x = np.rint((df.x.to_numpy() - df.x.min()) / 5000).astype(int)
    y = np.rint((df.y.to_numpy() - df.y.min()) / 5000).astype(int)
    z = grid(df)
    ix = z, y, x
    a = np.zeros((10, y.max() + 1, x.max() + 1))
    a[ix] = 1
    assert a.sum() == len(z)
    return ix, a


def setup():
    for name in development():
        d = read(name)
        s, z, h, y = aggregate(d)
        ix, m = loc(d)
        print(
            name[:16],
            m.shape[1:],
            len(s),
            y.sum(),
            round(h, 1),
            *[round(z[s >= np.quantile(s, q)].mean(), 1) for q in [0.90, 0.995, 0.999]],
            str(np.round(100 * np.bincount(z[y], minlength=10) / y.sum()).astype(int)),
        )


if __name__ == "__main__":
    setup()
