# Exchanging two stored bits

![Exchanging two stored bits](figure.png)

**Figure 1.** Each cell is the measured sum of the donor’s first two bits and the recipient’s last bit. Diagonal cells keep the original inputs.

All 64 transplanted states returned the donor’s first two inputs summed with the recipient’s third. Forty answers changed.

The recipient keeps its final operand while the donor contributes the intermediate sum and carry. Compare the physical exchange in true_swap.cpp to removal controls in effects.csv. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `effects.csv`, `summary.json`, `transplant-results.json`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 交换存好的两个比特

**图1。** 每格显示供体前两位与受体末位之和。对角线为供体与受体输入相同的对照。

64次移植均输出供体前两位与受体第三位之和，其中40次答案改变。

受体保留最后一个加数，供体提供中间和与进位。true_swap.cpp给出格场交换过程，effects.csv列出删除各位的对照。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`effects.csv`, `summary.json`, `transplant-results.json`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
