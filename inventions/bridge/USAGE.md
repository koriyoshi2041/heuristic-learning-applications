# Equal-mass bridges under moving loads

![Equal-mass bridges under moving loads](figure.png)

At fourfold linear mesh refinement, peak compliance fell from 140.14 to 133.92 for a moving pad and from 134.52 to 127.80 for two axles.

All seven bridges fill exactly 1,382 cells in a 144 × 24 domain. The comparison uses the reinforced end-post layout (`guarded`) and the refined design (`firm`). The pad spans two cells and the two axles are 12 cells apart. Lower compliance means greater stiffness in this linear plane-stress model. The checker reconstructs the material swaps and compares mesh samples with continuous maxima. The optional finite-element solve finds stationary points between samples. The classical MBB half-beam supplies a separate calibration.

[demo.html](demo.html) · [figure/result.png](figure/result.png) · [check/fine_summary.csv](check/fine_summary.csv) · [model/firm.3mf](model/firm.3mf)

## Figure / 图注

Material swaps and moving-pad compliance at fourfold mesh refinement. Both designs occupy 1,382 cells.

上图标出材料挪动位置，下图比较四倍加密网格下移动压头的柔度。两版均用1,382格材料。

Rebuild the figure / 重新绘图　`python3 -B plot.py` (NumPy, Matplotlib)

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 等重桥梁的移动载荷试验

网格沿每个方向加密四倍后，移动压头下的峰值柔度从140.14降至133.92，双轴车下从134.52降至127.80。

七种桥均在144×24网格中使用1,382格材料。对照为端柱补连版guarded和复测补强版firm。压头宽两格，双轴间距12格。在线弹性平面应力模型下柔度越低越硬。程序按记录重放材料交换，并核对网格采样与连续峰值。完整有限元程序另求采样点间的驻点。经典MBB半梁用于校准。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　NumPy, SciPy

```sh
python3 -B calibrate.py
python3 -B check/check.py
python3 -B check/finer.py
python3 -B check/consistency.py
```

## Sources and inputs / 数据与来源

- [DTU · moving-load reference](https://www.topopt.mek.dtu.dk/apps-and-software/stochastic-gradient-matlab)
- [DTU · MBB calibration](https://www.topopt.mek.dtu.dk/apps-and-software/efficient-topology-optimization-in-matlab)
