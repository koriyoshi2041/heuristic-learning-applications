# A wavefront and a sequence lock

![A wavefront and a sequence lock](figure.png)

**Figure 1.** One trigger writes the 100 sites in sequence. In the four-key experiment only order 1234 lights all four readouts.

A single trigger writes 100 sites in 7,945 steps. Of all 24 key permutations, only 1234 lights all four readouts.

The wave consumes a prearranged stripe. For the shorter lock, a key clears one column and the model evolves for 600 steps. Test different orders in the live demo. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `cell.json`, `test-results.json`, `wave.json`.

[Research background / reference implementation](https://arxiv.org/abs/1812.05433)

## 波前接力与顺序锁

**图1。** 一次触发依次写入100个站点。四键实验中，只有1234顺序能点亮全部四个读口。

一次触发在7,945步内依次写入100个站点。四个按键的24种排列里，只有1234能点亮全部四个读口。

一次性波前经过预先铺好的条带。较短的顺序锁把按键定义为清空一列，随后演化600步。可在演示中测试不同顺序。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`cell.json`, `test-results.json`, `wave.json`。

[研究背景与参考实现](https://arxiv.org/abs/1812.05433)
