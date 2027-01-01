# A programmable selector and a full adder

![A programmable selector and a full adder](figure.png)

**Figure 1.** Each group comes from one shared field. A mass above the dashed threshold decodes to one. The carry has weight two.

A selector maps 64 physical layouts to 2,048 function-input combinations. All eight full-adder inputs produced both correct bits in a single field.

The external wiring encodes the function into the starts. The field then evolves with a fixed rule. The two readouts are majority and parity. Under simultaneous one-cell jitter the selector made 3 errors in 512 held-out layouts at step 302 and zero at step 281. Recompute the unperturbed layouts with `node verify.cjs`. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `full-adder.jsonl`, `independent.json`, `recipe.json`, `selector.json`, `validation.jsonl`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 三输入选择器与全加器

**图1。** 每组来自同一格场。探测质量高于虚线记为1，进位的权重为2。

64个物理布局覆盖全部256种三输入布尔函数与八组输入，共2,048项。双输出全加器在同一格场中算对全部八组输入。

外部接线把函数编码到初始布局，之后场按固定规则演化。两个读口分别给出多数与奇偶。所有活跃图案同时随机偏移一格时，选择器在512次留出测试中第302步错3次，提前到281步全部正确。运行`node verify.cjs`重算无扰动布局。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`full-adder.jsonl`, `independent.json`, `recipe.json`, `selector.json`, `validation.jsonl`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
