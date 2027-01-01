# Repeated prisoners’ dilemmas

![Repeated prisoners’ dilemmas](figure.png)

The new entrant ranked first in 100 of 100 seeded replays, averaging 2.9098 points per turn against 2.8806 for Tit For Tat.

Compare entrants 94 and 92 in the same augmented field. The strategy was refined using this roster before seed evaluation. Rankings depend on the opponent pool. The two strategies cooperate when paired. The first tournament, modern strategies and memory-one opponents provide separate checks of earlier variants.


**Figure 1.** Each point is the average score per turn in a single reconstructed tournament. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

### Rebuild from source

For the original field, convert TourExec GRASR and K31R through K93R with Netlib f2c. Put the generated C files in `method/.build/rules/` and `f2c.h` and `libf2c.a` in `method/.build/lib/`. The bridge resets both seats for every match.

```sh
cd method
python3 -B bridge.py
python3 -B v3.py
clang++ -O3 -std=c++17 v3.cpp .build/bridge.o .build/lib/libf2c.a -o .build/v3
.build/v3 100
```

[Source and benchmark](https://github.com/Axelrod-Python/TourExec/tree/498b07394d215ce7d7df5bb7fd3aaa35eeda8317)

## 重复囚徒困境锦标赛

100次不同种子的重放中均获总分第一。每轮平均2.9098分，针锋相对为2.8806分。

比较加入新选手后同场参赛的94和92号。策略先按这组对手改进，再换种子复测。总排名取决于参赛阵容，两者直接交手时相互合作。另附早期版本在第一届比赛、现代策略和一步记忆对手上的结果。


**图 1.** 每个点表示一次重建锦标赛的每轮平均得分。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

### 从原始输入重跑

使用Netlib f2c转换TourExec的GRASR及K31R至K93R，生成的C文件放入`method/.build/rules/`，将`f2c.h`及`libf2c.a`放入`method/.build/lib/`。每场比赛开始时清空双方状态。

```sh
cd method
python3 -B bridge.py
python3 -B v3.py
clang++ -O3 -std=c++17 v3.cpp .build/bridge.o .build/lib/libf2c.a -o .build/v3
.build/v3 100
```

[原始资料与基准](https://github.com/Axelrod-Python/TourExec/tree/498b07394d215ce7d7df5bb7fd3aaa35eeda8317)
