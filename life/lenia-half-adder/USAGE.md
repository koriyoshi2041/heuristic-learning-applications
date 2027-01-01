# Single-cell tolerance in a half-adder

![Single-cell tolerance in a half-adder](figure.png)

**Figure 1.** Carry and sum trajectories are paired by logical input. Red points indicate perfect agreement across all compatible position combinations.

Two side interceptors raised single-shift accuracy from 60/64 to 64/64 on matched cases. Moving C two cells right then covered all 396,900 matched combinations of the two subcircuits.

Each present pattern can stay or move one axial cell. We count compatible pairs from separate carry and sum traces, with shared logical inputs. The 900 and 676 traces support the combined count. `cd complete && node verify.cjs` checks selected low-margin cases in the joint field. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `complete/calibrated.json`, `complete/redesign.jsonl`, `complete/single-field.json`, `complete/twin.jsonl`, `output/all_inputs.csv`, `output/simul_holdout.jsonl`, `output/twin.json`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 一位半加器的摆放容差

**图1。** 按共同逻辑输入匹配进位与个位轨迹。红点表示所有相容摆放组合都正确的读出时刻。

加两只侧向拦截图案后，同一组单格偏移从60/64升至64/64。再把C向右调两格，两路子电路配对的396,900种组合全部正确。

每个在场图案可以留在原位，或沿四个正交方向移动一格。按相同输入匹配900条进位轨迹和676条个位轨迹计算总数。运行`cd complete && node verify.cjs`在共同格场上复测接近阈值的样本。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`complete/calibrated.json`, `complete/redesign.jsonl`, `complete/single-field.json`, `complete/twin.jsonl`, `output/all_inputs.csv`, `output/simul_holdout.jsonl`, `output/twin.json`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
