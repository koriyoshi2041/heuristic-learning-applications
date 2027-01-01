# Writing a stationary bit

![Writing a stationary bit](figure.png)

**Figure 1.** A stored one blocks the probe. The final group uses symmetry-preserving accumulation and a 10,000-step wait.

Four colliding patterns leave a bit that survives 10,000 steps under symmetry-preserving accumulation. Under ordinary accumulation a probe passes through after 200 steps.

A fifth glider probes the site destructively. A blocked probe reads one. The two kernels in FullAdder/sim.cpp and StillStore/consistent.cpp use different summation orders. Compile each with c++ -O3 -ffp-contract=off -shared -fPIC to the same basename with a .dylib extension, then run python3 StillStore/register.py with NumPy. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `FullAdder/recipe.json`, `StillStore/cycles.jsonl`, `StillStore/growth.csv`, `StillStore/point.json`, `StillStore/register.jsonl`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 原位存储一比特

**图1。** 写入的1会挡住探针。最后一组保持对称累加，等待10,000步后再读。

四只图案碰撞写入一位。保持对称的累加顺序下等待10,000步仍能读出。普通累加下等待200步，探针已穿过。

第五只图案进行破坏性读取，受阻表示1。两份C++程序采用不同求和顺序，用c++ -O3 -ffp-contract=off -shared -fPIC分别编译成同名.dylib库，安装NumPy后运行python3 StillStore/register.py。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`FullAdder/recipe.json`, `StillStore/cycles.jsonl`, `StillStore/growth.csv`, `StillStore/point.json`, `StillStore/register.jsonl`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
