# Shortcuts requiring two openings

![Shortcuts requiring two openings](figure.png)

**Figure 1.** A shortcut requires both walls to open. The informed reset receives the opening time in advance. Meter error is bounded by 0.001.

At the second pressure solve, local updates found the shortest route in 131/183 mazes versus 71 for a global reset and 12 for continued growth.

Among 200 held-out mazes, either wall alone saves zero steps in 183 selected pairs. Flow errors are bounded by 0.001, with a conductance floor of 0.02 before renormalizing. Knowing the opening time in advance gives 134 early successes. By solve 12 local and global reached 175 and 183. Regenerate the full grid with cd wall-pairs && node pair.cjs held. paired.csv contains the twins rows at these settings. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `paired.csv`.

[Research background / reference implementation](https://pubmed.ncbi.nlm.nih.gov/17069858/)

## 两面墙同时打开才有捷径

**图1。** 同时打开两面墙才会出现捷径。已知时刻组提前获得开墙时间。流量计误差上限为0.001。

第2次求压，183张双墙迷宫有131张通过局部更新走到最短路。全网重置71张，继续生长12张。

200张新图中筛出183组互补双墙。单开任何一面都不省路。误差上限0.001，归一化前电导下限0.02。提前知道开路时刻的全网重置第二次达到134张。第12次局部、全网分别达到175和183。上方命令重算完整参数网格，paired.csv保留此设置下的twins行。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`paired.csv`。

[研究背景与参考实现](https://pubmed.ncbi.nlm.nih.gov/17069858/)
