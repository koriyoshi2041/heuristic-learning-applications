# Branching and counting in Conway’s Life

![Branching and counting in Conway’s Life](figure.png)

**Figure 1.** Outputs persist for three or more consecutive samples. Negative intermediate differences on the left are decoded as signed bytes.

The same GCD routine returned 6 for (48,18) and 7 for (35,14). Changing a multiplication loop from three to four passes moved the last output from 15 to 20.

We wrote the assembly programs for Nicolas Loizeau’s 8-bit computer. The two GCD inputs share the same 13 instructions after initialization. The check compares stable output spans with signed differences encoded in an unsigned byte. To run the cellular lattice, obtain the linked upstream revision and assemble the included programs there.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `fibonacci.asm`, `fibonacci.csv`, `fourth.asm`, `fourth.csv`, `gcd35.asm`, `gcd35.csv`, `gcd48.asm`, `gcd48.csv`, `multiply.asm`, `multiply.csv`.

[Research background / reference implementation](https://github.com/nicolasloizeau/scalable-gol-computer/tree/27d51b386593075d329a27baad5e67ef1488e588)

## 生命游戏中的分支与循环

**图1。** 输出持续至少三个连续采样点才保留。左图把中间差值按有符号字节解码。

同一段最大公约数程序对(48,18)和(35,14)分别输出6和7。乘法循环从三次改成四次，输出从15变成20。

我们为Nicolas Loizeau的八位计算机编写了汇编程序。最大公约数的两组输入在初始化后共用13条指令。脚本将稳定输出片段与八位补码表示的差值比较。完整格场运行需从上方链接取得对应版本的上游计算机并汇编本目录的程序。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`fibonacci.asm`, `fibonacci.csv`, `fourth.asm`, `fourth.csv`, `gcd35.asm`, `gcd35.csv`, `gcd48.asm`, `gcd48.csv`, `multiply.asm`, `multiply.csv`。

[研究背景与参考实现](https://github.com/nicolasloizeau/scalable-gol-computer/tree/27d51b386593075d329a27baad5e67ef1488e588)
