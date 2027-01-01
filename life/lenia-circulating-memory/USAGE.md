# A circulating four-bit memory

![A circulating four-bit memory](figure.png)

**Figure 1.** Left, all 256 sums at the longest delay. Right, exchanging copies of the low bit or all four bits between paired fields changes both readouts.

After 1, 2, 4 and 8 laps the stored XOR word drove all 256 additions at each delay. Swapping the low bit changed (10 XOR 5) + 1 from 16 to 15.

The first two operands vary through their XOR value. Each stored value is tested with 16 addends. The intervention exchanges copies of a stored bit on a periodic track. Compile `c++ -O3 -std=c++17 verify.cpp -o replay` and run `./replay < in1.txt` for a one-lap trace. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `audit.json`, `in1.txt`, `in2.txt`, `in4.txt`, `in8.txt`, `results1.json`, `results2.json`, `results4.json`, `results8.json`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 让异或结果绕回参与加法

**图1。** 左图为最长延时下的256个和。右图在两个场之间交换最低位或全部四位的副本，两个读数随之改变。

异或结果绕行1、2、4、8圈后，每种延时下的256次加法全部正确。交换最低位，(10 XOR 5)＋1从16变为15。

前两个操作数按其异或结果分组，每个存储值测试16个加数。干预交换周期轨道上同一位的副本。按上方C++命令重跑一圈。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`audit.json`, `in1.txt`, `in2.txt`, `in4.txt`, `in8.txt`, `results1.json`, `results2.json`, `results4.json`, `results8.json`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
