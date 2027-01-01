# A history-dependent response to a second pulse

![A history-dependent response to a second pulse](figure.png)

**Figure 1.** All treatments reuse the same 64 starts on one trajectory. Delaying the second pulse by another 120 steps narrows the survival difference.

With the same second pulse at step 24, 64/64 survived after a positive pulse, 2/64 after a blank and 0/64 after a negative pulse.

Each start is a time on one trajectory. Survival requires mass 40–110 after 100 more steps and displacement over 10 in the last 32 steps. The script also varies the gap between 22 and 26 steps and adds 120 steps as a delay control. To regenerate, obtain orbium_seeds.npz from [the upstream model](https://github.com/ChakshuGupta13/lab/tree/main/alife/gupta2026lenia/code) and run python3 trigger_final.py with NumPy and SciPy.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `random_wait.csv`, `trigger_final.csv`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 第二击的结果取决于第一击

**图1。** 各组使用同一条轨迹上的64个相同起点。第二击再延迟120步，存活差异缩小。

第24步施加相同的第二击，首击为正、空白、负时，64个起点分别存活64、2、0次。

64个起点取自同一条轨迹。再走100步后质量在40至110之间，且最后32步位移超过10，记为存活。另测间隔22至26步和延长120步的对照。将[原模型](https://github.com/ChakshuGupta13/lab/tree/main/alife/gupta2026lenia/code)的orbium_seeds.npz放在此处，安装NumPy和SciPy后运行python3 trigger_final.py。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`random_wait.csv`, `trigger_final.csv`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
