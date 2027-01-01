# A physical carry and a second operation

![A physical carry and a second operation](figure.png)

**Figure 1.** The five readouts encode the result in binary. Removing the carry changes four output bits.

ADD, XOR, OR and NAND followed by a five-bit mask passed 32,768 settings. Removing the carry turns 15 + 1 from 16 into 14. Restoring it recovers 16.

Step 1,319 reads the raw word. Step 1,680 reads surviving signals. The offline check decodes all addition ports, evaluates surgical controls and checks aggregate bit counts for both stages. Use `c++ -O3 -std=c++17 -ffp-contract=off proof-check.cpp -o replay && ./replay < proof-input.txt` for joint simulation. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `actual4.jsonl`, `proof-input.txt`, `proof-results.json`, `stage2.json`, `surgery.json`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 四位碰撞算术与后续掩码

**图1。** 五个读口表示二进制结果。切断进位后，四个输出位发生改变。

四种运算接五位掩码共32,768种设置全部通过。截断进位后，15＋1从16变成14，放回后恢复16。

第1,319步读原始结果，第1,680步读掩码作用后留下的信号。离线检查逐位解码加法、比较干预并重算两阶段的总亮位数。上方C++17命令可重演联合模拟。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`actual4.jsonl`, `proof-input.txt`, `proof-results.json`, `stage2.json`, `surgery.json`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
