# Redistributing launch velocity

![Redistributing launch velocity](figure.png)

**Figure 1.** Each group contains the same 32 perturbed starts at ±1 mm. Horizontal marks indicate the median.

A single three-mass velocity change took a fixed runner from 0/32 to 32/32 starts beyond 5 m. The same 32 starts passed at 180, 360 and 720 Hz.

The eight-second runs use ±1 mm initial position jitter. Reflecting velocity components preserves kinetic energy, linear momentum and angular momentum. Run c++ -O3 -std=c++17 angular.cpp -o test && ./test 2 3 6 17 to regenerate both the 1 mm and 5 mm groups. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `angular_validate.csv`, `pairs.csv`, `strict_start.csv`.

[Research background / reference implementation](https://www.karlsims.com/evolved-virtual-creatures.html)

## 起跑时重新分配速度

**图1。** 三种积分频率复用同一批32个起姿，坐标扰动为±1毫米。短横线标出中位数。

只改变三个质点的起始速度，同一个体跑过5米的起姿从0/32变为32/32。同一组起姿在180、360和720 Hz下都通过。

测试时长八秒，起姿坐标扰动±1毫米。速度反射保留动能、线动量和角动量。上方命令同时重算1毫米和5毫米两组。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`angular_validate.csv`, `pairs.csv`, `strict_start.csv`。

[研究背景与参考实现](https://www.karlsims.com/evolved-virtual-creatures.html)
