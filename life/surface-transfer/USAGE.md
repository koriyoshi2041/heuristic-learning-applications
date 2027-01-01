# A runner stalls between two trained surfaces

![A runner stalls between two trained surfaces](figure.png)

**Figure 1.** Both curves use the same selected runner, seed 20270104. Each point includes a one-second settling phase on the test surface.

A selected runner covered 5.75 m on ice and 6.95 m on sand, yet moved −0.09 m at friction 0.21. Changing only the one-second settling surface to 0.20 brought it to 6.95 m.

Seed 20270104 was selected from the eight-seed scan across 80 intermediate surfaces. These distances use 180 Hz and eight seconds of movement. The control changes the passive settling surface only. Run python3 dense.py with clang++ for the full scan. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `dense.csv`, `dual.csv`, `jitter.csv`, `min_720.csv`, `surface_swap.csv`.

[Research background / reference implementation](https://www.karlsims.com/evolved-virtual-creatures.html)

## 两端都能跑，中间地面却会失速

**图1。** 两条曲线使用同一只选手，种子为20270104。每个测点先在对应地面上被动沉降一秒。

同一只选手在冰上跑5.75米、沙地6.95米，摩擦系数0.21时倒退0.09米。仅把起跑前一秒的地面改成0.20，正赛仍用0.21，就跑出6.95米。

在八个种子、80种中间摩擦系数的扫描中选取种子20270104。积分频率180 Hz，比赛时长八秒。对照只改被动沉降时的地面。安装clang++后运行python3 dense.py重算扫描。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`dense.csv`, `dual.csv`, `jitter.csv`, `min_720.csv`, `surface_swap.csv`。

[研究背景与参考实现](https://www.karlsims.com/evolved-virtual-creatures.html)
