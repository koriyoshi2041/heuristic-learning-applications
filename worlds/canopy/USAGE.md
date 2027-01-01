# A leaf at the edge of a permanent shadow

![A leaf at the edge of a permanent shadow](figure.png)

At a fixed 15° sun angle, raising one leaf’s far half improved its modeled light-use gain by 19% but cost its neighbor 95%. Once every leaf copied it, each retained 48% of the original gain.

The model uses equally spaced, opaque, two-sided ribbons of unit length, with support spacing 4/3. Light comes from the left. A visible segment with projected width per unit length r earns 4r/(1+4r). The checker clips projected intervals to remove shadowed portions and compares 25 pairings with the numerical ray traces.

A leaf can extend vertically to the shadow boundary before opening out. Against neighbors of this shape, the best response at a fixed midpoint attains 0.37985458. The supporting-line proof covers monotone, piecewise-linear leaves of arbitrary finite segment count. Moving the support by 5% of total length raises the focal leaf’s gain to 0.40457594. These gains model direct illumination without scattering or bending costs.

[三段折叶的上界.md](三段折叶的上界.md) · [pathway.csv](pathway.csv) · [more_folds.csv](more_folds.csv) · [02-Canopy.svg](02-Canopy.svg)

## Figure / 图注

A raised leaf shades its neighbor. The lower row compares four uniform canopies under the same 15° light.

抬高一片叶子会遮住邻株。下图比较15°直射光下四种整行叶形的单株收益。

## Offline verification

Run in this directory with Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 固定斜阳下的三段折叶

恒星固定在地平线上方15°时，一片叶子抬高背光侧，光能收益增加19%，紧邻的下一株损失95%。整行照做后，每株只剩原收益的48%。

模型用等距、不透光、双面受光的单位长薄带表示叶片，支点间距4/3。可见段每单位长度的投影宽度为r，收益为4r/(1+4r)。程序通过投影区间相减计算阴影，对照25种邻株与目标叶组合的射线追踪。

让叶片先垂直伸到影缘，再向外展开。邻株采用这种形状时，固定中点的单株最佳反应达到0.37985458。上界证明覆盖水平坐标单调的任意有限段折线。只移动本株支点至全长45%处，收益即升至0.40457594。模型采用直射光，忽略散射与弯曲成本。

在本目录用Python 3.11或更新版本执行 `python3 -B check.py` 即可离线复核，仅需标准库。

## Rebuild / 重现实验

The following scripts regenerate tables in place. Use a working copy with NumPy. Figure scripts also require Matplotlib.

下列程序会重写结果表。建议在副本中使用NumPy重算，制图脚本另需Matplotlib。

```sh
python3 -B challenge.py
python3 -B repeat.py
python3 -B pathway.py
python3 -B canopy.py
python3 -B bound.py
python3 -B 02-Canopy.py
```

## Sources / 来源

- [Heath et al. · forests on synchronously rotating planets](https://www.as.utexas.edu/astronomy/education/spring02/scalo/heath.pdf#page=10)
- [Hikosaka and Hirose · leaf angle competition](https://doi.org/10.1080/11956860.1997.11682429)
- [Bressan et al. · plant competition](https://doi.org/10.1016/j.jde.2020.01.013)
