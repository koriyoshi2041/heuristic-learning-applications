# Sixteen operations on a four-bit word

![Sixteen operations on a four-bit word](figure.png)

**Figure 1.** The first run in the 256-run panel increments the stored word on every pass. The sixteenth update wraps 15 to zero.

All 256 sixteen-operation runs matched the register and carry sequence through 438,448 steps. Sixteen successive increments brought zero back to zero.

The four sum bits feed back through fixed collision paths. The initial layout also supplies finite instruction pulses. The script decodes 33,792 mass measurements. Simulate wraparound with python3 run.py 15 INC and a C++17 compiler. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `design.json`, `long.json`, `seed.json`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 四位累加器连续执行十六拍

**图1。** 256次实验中的第一条记录每拍递增一次。第16拍发生溢出，15回到零。

256次连续十六拍的实验中，寄存器和进位均与预期一致，最长读到第438,448步。连续递增16次，零回到零。

四个和位沿固定碰撞路径反馈，初态中预置有限个指令脉冲。脚本解码33,792次质量观测。安装C++17编译器后运行python3 run.py 15 INC观察溢出回零。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`design.json`, `long.json`, `seed.json`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
