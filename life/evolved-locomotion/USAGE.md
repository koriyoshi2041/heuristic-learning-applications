# Evolving a gait on ice

![Evolving a gait on ice](figure.png)

**Figure 1.** Thin lines pair each lineage before and after selection on ice. The dark line connects the two medians.

After 60 generations on sand and another 60 selected on ice, median ice distance rose from 1.22 to 5.70 m. Sand distance fell from 9.64 to 4.17 m. All eight lineages followed this tradeoff.

Each seven-mass runner receives eight seconds at 180 Hz. Each generation keeps four of 48 runners. The demo follows the first lineage whose ice distance went from −0.028 m to 5.95 m. Repeat the race simulation with c++ -O3 -std=c++17 race.cpp -o race && ./race. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `control.csv`, `dense.csv`, `fresh.csv`.

[Research background / reference implementation](https://www.karlsims.com/evolved-virtual-creatures.html)

## 从沙地跑到冰面

**图1。** 细线连接同一条种系改用冰面选拔前后的成绩，深色线连接两代的中位数。

先在沙地选拔60代，再在冰面选拔60代。冰面距离中位数从1.22米升至5.70米，沙地从9.64米降至4.17米。八条种系方向一致。

每个七质点个体跑八秒，每秒积分180步，每代48只保留前四。演示展示第一条种系，冰面从−0.028米变为5.95米。按上方C++17命令可重跑模拟。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`control.csv`, `dense.csv`, `fresh.csv`。

[研究背景与参考实现](https://www.karlsims.com/evolved-virtual-creatures.html)
