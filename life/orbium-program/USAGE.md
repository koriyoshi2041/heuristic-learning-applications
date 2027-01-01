# Stored instructions in Orbium

![Stored instructions in Orbium](figure.png)

**Figure 1.** Every fifth operation completes an instruction. At the three boundaries the original reads 5, 6, 4 and the intervention reads 5, 4, 5.

Two encodings of a two-instruction program matched all 96 instruction boundaries across 32 starts. Program 01 reads Flip, Flip, Keep and restores its four-bit word.

The program bits, address and data share one word. Cutting the address signal changes the trace from 4,5,6,4 to 4,5,4,5. The initial field contains a finite supply of carriers. Run `python3 tiny/play.py 01` with a C++17 compiler to simulate the field. The four-bit accumulator also accepts `python3 run.py 15 INC`. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `design.json`, `seed.json`, `tiny/execution.json`, `tiny/intervene.json`, `tiny/machine.json`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 原版Orbium存储程序

**图1。** 每五次微操作完成一条指令。三个指令边界上，原场读出5、6、4，移除地址信号后读出5、4、5。

两种两指令编码、32组起点的96次指令边界全部吻合。程序01依次执行翻转、翻转、保持，四位字回到初态。

程序、地址、数据共用一个字。移除地址信号后，十进制轨迹由4、5、6、4变为4、5、4、5。载体在初态中有限预置。安装C++17编译器后运行`python3 tiny/play.py 01`重算格场，也可用`python3 run.py 15 INC`运行四位累加器。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`design.json`, `seed.json`, `tiny/execution.json`, `tiny/intervene.json`, `tiny/machine.json`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
