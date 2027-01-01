# Reversing a moving runner

![Reversing a moving runner](figure.png)

**Figure 1.** The predictor chooses a single impulse from the current state. Each integration rate uses the same 128 held-out starting poses.

A 1.5 s forecast picked a reversal time for 128/128 starts at 360 Hz. The best fixed time selected on separate starts reversed 71/128.

Swap foot velocities along the foot-to-foot axis once. The untouched control must gain over 4 m in six seconds, while the treated runner loses over 1 m in six seconds and over 1 m in the final three. The same starts yield 128/128 at 180 Hz and 125/128 at 720 Hz. Run c++ -O3 -std=c++17 mid_adtest.cpp -o test && ./test. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `mid_adapt_test.csv`, `mid_openloop.csv`.

[Research background / reference implementation](https://www.karlsims.com/evolved-virtual-creatures.html)

## 在奔跑中掉头

**图1。** 预测法根据当前状态选择一次施力时刻。三个积分频率使用同一批128个留出起姿。

360 Hz下用1.5秒预测选择施力时刻，128/128个起姿掉头成功。独立选出的最佳固定时刻为71/128。

沿两脚连线交换一次速度分量。对照组六秒前进超过4米，干预组六秒与最后三秒分别倒退超过1米，计为成功。同一批起姿在180与720 Hz分别成功128与125次。上方命令重算预测组。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`mid_adapt_test.csv`, `mid_openloop.csv`。

[研究背景与参考实现](https://www.karlsims.com/evolved-virtual-creatures.html)
