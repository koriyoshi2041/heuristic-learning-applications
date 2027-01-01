# Copying one signal to four tracks

![Copying one signal to four tracks](figure.png)

**Figure 1.** With the input present at launch, teal cells indicate surviving signals at step 1,568. Each set mask bit blocks one corresponding track.

Twelve fixed helper patterns turn one input into four outputs. All 32 combinations of input and individual blockers passed at step 1,568.

Each forward port implements X AND NOT Y. Reverse probes implement Y AND NOT X. Run `python3 fanout.py` to reconstruct the launch geometry and probe coordinates for both the two- and four-output versions.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `fan4-597.json`, `four-probes.json`, `probes650.json`, `validation.json`.

[Research background / reference implementation](https://arxiv.org/abs/2609.01348)

## 一只输入控制四条支路

**图1。** 发射时输入为1，青色表示第1,568步仍有信号。掩码中每个置1的位拦截对应支路。

12只固定辅助图案把一路输入分成四路。第1,568步，输入与四个拦截开关的32种组合全部正确。

正向读口实现X且非Y，反向读口实现Y且非X。运行`python3 fanout.py`重建双路与四路的发射位置及读口坐标。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`fan4-597.json`, `four-probes.json`, `probes650.json`, `validation.json`。

[研究背景与参考实现](https://arxiv.org/abs/2609.01348)
