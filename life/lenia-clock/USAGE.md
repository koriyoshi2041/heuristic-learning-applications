# Four Gray-code phases

![Four Gray-code phases](figure.png)

**Figure 1.** Each first-cycle transition changes exactly one bit. Each phase completed 1,024 cycles with zero decoding errors.

Each of four starts completed 1,024 Gray-code cycles on a 32×32 periodic field. A one-cell perturbation of 10⁻⁹ caused the first wrong read 120 steps later.

Two fixed cells are read every eight steps. The unperturbed stripe is uniform across rows. Try the one-cell nudge on 32 rows and on three rows in the local demo. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `clock.json`, `results.json`, `web-check.json`.

[Research background / reference implementation](https://arxiv.org/abs/1812.05433)

## 四态格雷码钟

**图1。** 首圈的每个转换只改变一位。四个相位各走完1,024圈，解码错误均为零。

32×32周期场的四种起始相位各走完1,024圈。单格施加十亿分之一扰动，120步后首次读错。

每八步读取两个固定格，初态每一行完全相同。可在本地演示中分别用32行和3行试验单格扰动。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`clock.json`, `results.json`, `web-check.json`。

[研究背景与参考实现](https://arxiv.org/abs/1812.05433)
