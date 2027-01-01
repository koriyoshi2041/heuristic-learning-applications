# Solar coatings for direct and oblique light

![Solar coatings for direct and oblique light](figure.png)

Against a locally refined Fig. 8 design, 32-layer normal-incidence photon absorption rose from 89.366% to 89.555%. A separate oblique design raised the 45° result from 74.76% to 78.68%.

The stack alternates relative permittivities 2 and 3 on 30 µm of amorphous silicon. At normal incidence we search thicknesses from 30 to 250 nm, with 16,000 scalar calls for 32 layers. The check integrates absorption over 375–750 nm from the 300-point PyMoosh spectrum and stored prescriptions. This optical metric counts absorbed photons. The oblique design uses additional gradient evaluations at 20°, 40° and 60°, giving 89.30% at normal incidence. At 45° we average both polarizations on 1,801 wavelengths. The 10-layer designs tie after refinement.

[deep/coatings.png](deep/coatings.png) · [deep/fig8.csv](deep/fig8.csv) · [deep/balanced_angles.csv](deep/balanced_angles.csv) · [deep/combined_angles.csv](deep/combined_angles.csv)

## Figure / 图注

Film thickness and photon absorption versus incidence angle for three 32-layer coatings on amorphous silicon.

三种32层非晶硅减反膜的逐层厚度，以及光子吸收率随入射角的变化。

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 兼顾正射和斜射的太阳能减反膜

与局部精调后的图8设计相比，32层正射光子吸收率从89.366%升至89.555%。另行优化的斜射版在45°下从74.76%升至78.68%。

在30微米非晶硅上交替铺设相对介电常数为2和3的薄膜，层厚限制在30至250纳米。32层法向版使用16,000次标量目标调用。程序按PyMoosh的300点光谱与膜厚配方重算375至750纳米波段的吸收光子比例。斜射版另用20°、40°、60°的梯度优化，正射为89.30%。45°对照使用1,801个波长点和两种偏振平均。10层原题精调后双方持平。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　NumPy, SciPy, PyMoosh 4.0.1

```sh
cd deep
python3 -B search.py
python3 -B trade.py
python3 -B replay.py
python3 -B tightened.py
python3 -B stress.py
```

## Sources and inputs / 数据与来源

- [Bennet et al. · Fig. 8](https://arxiv.org/pdf/2309.09760#page=13)
- [Yin et al. · archived runs](https://doi.org/10.5281/zenodo.15073784)
- [PyMoosh](https://github.com/AnMoreau/PyMoosh)
