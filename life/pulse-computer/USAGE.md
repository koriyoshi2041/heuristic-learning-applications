# A self-clocked cellular computer

![A self-clocked cellular computer](figure.png)

**Figure 1.** The lower trace counts circuit cells differing from their initial values. All 285,945 cells match again at instruction 384.

The 8-bit Fibonacci program returns all 285,945 circuit cells to their initial values after 384 instructions (21,989,376 synchronous steps). Removing one clock pulse changes the second register pair from (1,2) to (1,0).

We designed a 3D single-channel continuous cellular automaton with six neighbours. The circuit carries its own clock. The 16-bit mixed eight-line program reached (1568,2225) after 24 instructions in a separate cell-by-cell replay. A path solver verified the 98,304-instruction 16-bit Fibonacci cycle. This rule is distinct from standard Orbium.

Run `python3 machine.py --count 14 'FIB?' HOLD` for a branch on overflow. For the independent C++17 baseline, run `cd check && c++ -O3 -std=c++17 -ffp-contract=off field.cpp -o field && ./field 384 < paths.txt`. Use `python3 periodic.py` from the case root for the longer path-level test.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `check/audit.json`, `check/controls.csv`, `check/paths.txt`, `check/period.csv`, `check/probe.csv`, `check/wide/audit.json`, `check/wide/paths.txt`, `check/wide/raw.csv`, `check/wide/words.csv`, `cycle16x8.json`, `field16x8.json`, `field8.json`.

[Research background / reference implementation](https://arxiv.org/abs/1812.05433)

## 自主时钟与八行程序

**图1。** 下图显示与初态不同的线路格数。到第384条指令，285,945个格点全部回到初态。

八位斐波那契程序运行384条指令后，285,945个线路格点全部复原，共21,989,376次同步更新。撤掉一枚时钟脉冲，第二次数对从(1,2)变成(1,0)。

我们设计了三维单通道连续元胞自动机，每格与六个邻居交换信号，时钟由场内维持。十六位八行混合程序逐格运行24条指令后得到(1568,2225)。加速路径求解器验证了十六位斐波那契程序的98,304条指令周期。这里用的是自定义规则，与原版Orbium分开评估。

运行`python3 machine.py --count 14 'FIB?' HOLD`可检查溢出分支。按上方C++17命令重算原始格场。长周期的路径复算在本目录运行`python3 periodic.py`。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`check/audit.json`, `check/controls.csv`, `check/paths.txt`, `check/period.csv`, `check/probe.csv`, `check/wide/audit.json`, `check/wide/paths.txt`, `check/wide/raw.csv`, `check/wide/words.csv`, `cycle16x8.json`, `field16x8.json`, `field8.json`。

[研究背景与参考实现](https://arxiv.org/abs/1812.05433)

## The 16-bit cycle · 十六位循环

![Active pulses and the first 16-bit Fibonacci overflow](01-life.png)

The left panel projects the circuit with the vertical axis compressed. The 73 orange dots are active pulses in instruction 24. On the right, 28,657 + 46,368 wraps to 9,489. A C++ replay supplies the first 24 instructions. Over the full cycle, the path solver found zero differences across the 2,890,403 circuit cells after 98,304 instructions.

Run `python3 -B fibonacci/redraw.py` with NumPy, Matplotlib and Arial to plot the saved records. To regenerate them, run `python3 -B fibonacci/field.py` with a C++17 compiler, then `python3 -B fibonacci/simulate.py` for the complete register trace.

左图压缩了竖直方向的尺度，橙点是第24条指令执行中的73枚脉冲。右图中，28,657与46,368相加，保留低16位得到9,489。前24条指令由C++逐格模拟。路径求解器走完98,304条指令后，电路上的2,890,403个格点全部回到初态。

安装NumPy、Matplotlib和Arial字体后，运行`python3 -B fibonacci/redraw.py`即可用随附记录重绘。重新生成记录时，用C++17编译器和`python3 -B fibonacci/field.py`运行逐格模拟，再用`python3 -B fibonacci/simulate.py`生成完整的寄存器轨迹。
