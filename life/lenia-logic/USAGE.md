# Programming two gliders by displacement

![Programming two gliders by displacement](figure.png)

**Figure 1.** Each column decodes four detector masses at step 302 for one launch offset. Teal marks an active output.

Sixteen relative starts implement all sixteen two-input Boolean functions. The independent FFT replay agrees on all 64 inputs at step 302.

A and B each move one glider one cell. The second glider’s baseline offset selects the truth table. Separate runs summed together light all four XOR inputs. Joint collisions light only 01 and 10. Across 24 launch phases with integer recentering, 1,118/1,536 outputs agree. Run `node test-two.cjs` or `python3 fft-check.py` with NumPy and SciPy for independent field simulations. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `aligned.json`, `controls.json`, `fft-check.json`, `recipe.json`, `two.json`, `vary.json`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 两只滑行图案的十六种逻辑

**图1。** 每列来自一个起点偏移，按第302步的四个探测质量解码。青色为输出1。

调整两只Orbium的相对起点，实现全部16种二输入布尔函数。第302步的64组输入均通过独立FFT复算。

A、B各移动一只图案一格，第二只的基准偏移选择真值表。分别运行再叠加，异或四项全亮。共同演化时仅01和10亮起。更换24种起始相位并按整数格对齐，1,536项中1,118项正确。可运行`node test-two.cjs`，或安装NumPy与SciPy运行`python3 fft-check.py`。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`aligned.json`, `controls.json`, `fft-check.json`, `recipe.json`, `two.json`, `vary.json`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
