# A three-glider collision relay

![A three-glider collision relay](figure.png)

**Figure 1.** With all three inputs active, moving or deleting the relay at step 150 lights the output on every trial. Restoring the full A–B field reproduces the original pattern.

The relay computed C AND NOT (A AND B) on 1,020 of 1,024 inputs. Replacing the entire A–B field matched the unmodified result in all 128 trials.

Each trial uses eight Boolean inputs at matched launch phases. With all inputs active, remove or displace the intermediate pattern at step 150 and the output lights in all trials. Compare the unmodified field at step 284 in the demo. Restoring only the local fragment reproduced 125 of 128 outcomes. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `output/intervene-full.jsonl`, `output/physical.jsonl`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 三级碰撞中的中继信号

**图1。** 三路输入全开。第150步移开或删除中继后，所有试验输出均亮起。恢复完整的A、B两路演化结果，读数回到原样。

中继在1,024次输入中1,020次算对C且非(A且B)。换入完整的A、B两路演化结果后，128次都回到原结果。

每组固定起始相位，遍历八种输入。三路全开时，第150步删除或移开中间图案，128次输出全亮。演示展示第284步的原始读出。仅放回局部片段时，125/128次与原结果一致。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`output/intervene-full.jsonl`, `output/physical.jsonl`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
