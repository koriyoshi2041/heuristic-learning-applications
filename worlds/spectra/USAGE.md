# Distinguishing vegetation from minerals

![Distinguishing vegetation from minerals](figure.png)

Adding 690 and 720 nm to the 670 and 850 nm bands reduced the maximum maple coverage that a mineral mixture could mimic from 95.9% to 43.4%. These bounds use the expanded library of 2,083 geological spectra, 20 nm rectangular passbands and absolute reflectance tolerance 0.005 in each band.

The two extra bands were selected from 1,178 admissible pairs using a smaller USGS library. Each side can choose its own geological background, with nonnegative area weights summing to one. The check reconstructs mixtures from the band averages and compares each feasible solution with a matching linear upper bound.

A separate control uses measured spectra of coarse TS-10A sodalite. With all six TS-10A records held out, mixtures matching the two instruments require at least 3.22% and 3.17% vegetation at 670, 700, 730 and 850 nm. Adding 450 and 480 nm raises the minima to 27.17% and 23.17%. Restoring the other instrument’s coarse sample permits a purely geological fit in both cases. The experiment tests an incomplete reference library using synthetic surface mixtures.

[Mixtures and bounds](audit.json) · [Sodalite minimum fractions](minimum_proof.json) · [Grain-size tests](grain.csv) · [Sodalite figure](05-Sodalite.png)

## Figure / 图注

One mineral mixture matches the maple surface at three bands. Jointly adding 690 and 720 nm constrains every admissible mixture.

同一矿物配方能在三个波段模仿含枫叶的地表。联合加入690和720纳米会进一步约束所有可行配方。

## Offline verification

Run in this directory with the Python 3.11+ standard library.

```sh
python3 -B check.py
```

## 区分植物和矿物的地表光谱

从670与850纳米起步，加入690与720纳米后，矿物混合能模仿的枫叶覆盖率上限从95.9%降至43.4%。对照使用扩大后的2,083条地质光谱，矩形带宽20纳米，每个通道允许0.005的绝对反射率偏差。

先在较小的USGS库中比较1,178种合规波段对，选出新增的两个波段。两侧可以分别选择地质背景，各材料按非负面积比例混合。检查脚本用带通均值重建实际配方，并对照相应的线性上界。

另一组对照使用粗粒方钠石TS-10A的两台仪器记录。移出该样品全部六条参照后，在670、700、730、850纳米上，拟合至少要加入3.22%和3.17%的植物光谱。再加450和480纳米时，下限分别升到27.17%和23.17%。补入另一台仪器测得的同一粗粒样品后，两边都可用纯地质材料解释。这项实验通过合成地表检验参照库缺失的影响。

在本目录执行 `python3 -B check.py` 即可离线复核，仅需Python 3.11以上版本及标准库。

## Rebuild / 重现实验

Use a working copy with NumPy 2 and SciPy. The supplied [band averages](bands.csv.gz) cover 450–1,000 nm in 10 nm steps. The optional `data.py` reads local copies of both source archives listed in [sources.json](sources.json). Figure scripts additionally require Matplotlib.

在副本里用NumPy 2和SciPy按以下顺序重算。随附450至1,000纳米、步长10纳米的带通均值。若从头提取，可向data.py提供sources.json所列两个原始文件所在的本地目录。制图另需Matplotlib。

```sh
python3 -B search.py
python3 -B test.py
python3 -B limits.py
python3 -B grain.py
python3 -B check_bounds.py
python3 -B triples.py
python3 -B 01-Spectra.py
python3 -B 05-Sodalite.py
```

## Sources / 来源

- [USGS Spectral Library version 7](https://doi.org/10.5066/F7RR1WDJ)
- [ECOSTRESS Spectral Library](https://speclib.jpl.nasa.gov/)
- [USGS data mirror, pinned revision](https://github.com/Skylar-TyZhang/EX-spec/tree/06598564cd6cb19cfd3663cb732f759c821bd83c/ASCIIdata/ASCIIdata_splib07a)
- [ECOSTRESS data mirror, pinned revision](https://github.com/vclab/spectrum-text-data/tree/637d6eede67afac6518e14ac9b244dd539ba06d3/data)
