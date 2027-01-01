# Three four-bit operands in one field

![Three four-bit operands in one field](figure.png)

**Figure 1.** The third operand stays at 15. The donor replaces the intermediate sum with 30 minus that sum, reversing the gradient across all 256 input pairs.

All 4,096 triples produced the correct six-bit result. Swapping the intermediate sum with a complementary run changed 3,840 answers.

At step 19,632 we exchange the five stored bits while leaving the third operand in place. The 15 + 15 + 15 example changes from 45 to 15. With C++17 installed run `python3 machine.py 15 15 15` and repeat with `--swap`. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `combined.json`, `field.json`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 同一格场中的两次四位加法

**图1。** 第三个加数固定为15。供体将中间和替换为30减去原值，256个输入对的梯度因此反向。

4,096组三个四位数的六位输出全部正确。与输入取反的另一份场交换中间和，3,840次答案改变。

第19,632步交换五个中间和位，第三个加数留在原处。15＋15＋15的输出从45变成15。安装C++17编译器后运行`python3 machine.py 15 15 15`，再加`--swap`对比。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`combined.json`, `field.json`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
