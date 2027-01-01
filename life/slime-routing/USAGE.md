# A flow network finds a new shortcut

![A flow network finds a new shortcut](figure.png)

**Figure 1.** Each point counts mazes whose current route matches the shortest length from breadth-first search.

By the second pressure solve, local updates reached a shortest path in 146/197 mazes versus 78/197 for a global reset. They touched 10.5% of live pipes.

The network senses one new link through exact flow readings on existing links. BFS supplies the reference. At solve 12 the counts are 196 versus 197. In a separate cut test the first solution hit the shortest route on 92/100 versus 60/100 from reset. Run node change-study/trial.cjs held to regenerate the shortcut trials. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `change-study/held.csv`, `measurements.csv`.

[Research background / reference implementation](https://pubmed.ncbi.nlm.nih.gov/17069858/)

## 用旧管道流量感知新捷径

**图1。** 每个点表示当次路线长度与广度优先搜索最短距离相同的迷宫数。

第二次求压时，局部更新在197张迷宫中146张走最短路，全网重置为78张。局部更新涉及10.5%的有效管道。

网络通过旧管道的精确流量感知新开的一条路，用广度优先搜索核验。第12次求压两组分别达到196和197张。单独的断路测试中，首次求解走最短路的有92/100张，重置后为60/100。运行node change-study/trial.cjs held重算开路实验。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`change-study/held.csv`, `measurements.csv`。

[研究背景与参考实现](https://pubmed.ncbi.nlm.nih.gov/17069858/)
