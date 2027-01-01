# A register cycle with finite carriers

![A register cycle with finite carriers](figure.png)

**Figure 1.** Each cell gives a pair of two-bit register values. The first and last rows agree in every column.

Six successive modulo-four updates matched all 16 initial pairs. The registers returned to their initial pairs after 1,433,136 field steps, with 6,976 measured port values.

Each register uses two bits. Nine control words implement one update. A finite train of gliders is loaded at the start. Only the register pair is tested for recurrence. Run `python3 Fib/orbit.py` with C++17 for a full field replay.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `Fib/fib.json`, `Fib/pairs.json`, `design.json`, `seed.json`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 有限载体下的双寄存器循环

**图1。** 每格为两个两位寄存器的数值。首行与末行逐列一致。

全部16种初始数对各连续更新六次，按模4做斐波那契递推。经过1,433,136步，寄存器数对复原，6,976次读口测量全部吻合。

两组寄存器各占两位，九个控制字执行一次更新。初态预放有限数量的移动图案，周期检验针对寄存器数对。安装C++17编译器后用`python3 Fib/orbit.py`进行格场复算。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`Fib/fib.json`, `Fib/pairs.json`, `design.json`, `seed.json`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
