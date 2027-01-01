# A mechanically corrected lunar phase dial

![A mechanically corrected lunar phase dial](figure.png)

Over 3,711 lunar phases in 2026–2100, mean absolute timing error was 488.29 min at constant speed, 9.26 min with five classical terms and 8.81 min with fitted cams.

The eight-gear carrier realizes the specified mean period of 2,657,753/90,000 days exactly. A residual analysis of 2001–2025 daily solar and lunar longitudes from Astronomy Engine 2.1.19 sets the correction periods. The check evaluates the stored Fourier profiles at every predicted quarter crossing, including 4,947 historical events. The first two columns of each event table hold the NASA Universal Time timestamps and phase indices. The CAD file shows the constant-speed train. The timing comparison models the additional cam assembly.

[demo.html](demo.html) · [figures/timing.png](figures/timing.png) · [cad/core.glb](cad/core.glb) · [simple.svg](simple.svg) · [future.csv](future.csv) · [past.csv](past.csv)

## Figure / 图注

A single first-quarter crossing and the cumulative error distribution for 3,711 phase events illustrate the effect of variable-speed correction.

左图展示一次上弦过线时刻，右图比较3,711次月相事件的绝对时差累积分布。

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 齿轮与五片凸轮构成的月相仪

对照2026至2100年3,711次月相事件，匀速、经典五项和拟合五片凸轮的平均绝对时间误差分别为488.29、9.26和8.81分钟。

八齿轮匀速芯精确实现指定的平均周期2,657,753/90,000天。利用Astronomy Engine 2.1.19在2001至2025年的逐日黄经差寻找修正周期。程序在各个预测时刻重算表盘角度，另核对1901至2000年4,947次事件。两张事件表前两列保存NASA的世界时和月相编号。三维图展示匀速芯，时刻仿真另加凸轮校正。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　NumPy, SciPy

```sh
python3 -B gear.py
python3 -B learn.py
python3 -B refine.py
python3 -B shapes.py
```

## Sources and inputs / 数据与来源

- [Fred Espenak · NASA / GSFC 2001–2100](https://eclipse.gsfc.nasa.gov/phase/phases2001.html)
- [NASA / GSFC 1901–2000](https://eclipse.gsfc.nasa.gov/phase/phases1901.html)
- [Astronomy Engine](https://github.com/cosinekitty/astronomy)
- [Mean lunar period used by IWC](https://press.iwc.com/most-precise-lunar-phase-wristwatch-iwc-eternal-calendar-holds-world-record-en/)

## From gears to timing · 从齿轮到时差

![Eight-gear drive and the cumulative timing error for 3,711 phase events](03-moon.png)

The rendering shows the [constant-speed gear train](cad/core.glb). The curves plot the share of events with absolute errors up to each time threshold in [future.csv](future.csv), using the columns `mean` and `five`. The classic five-term model, a closer reference, averages 9.26 minutes against 8.81 minutes with the fitted cams.

左图是[匀速轮系](cad/core.glb)的渲染。右图用[月相表](future.csv)的`mean`和`five`列，计算绝对时差落在各个阈值内的月相事件比例。更接近的参照是经典五项模型，平均时差9.26分钟，拟合五片凸轮为8.81分钟。
