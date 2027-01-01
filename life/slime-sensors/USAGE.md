# How many flow meters are enough?

![How many flow meters are enough?](figure.png)

**Figure 1.** Left, targets separable at a meter error of ±0.001. Right, minimum fixed meter counts with standby conductance, calibrated separately for each map.

With standby conductance, all 203 paired shortcuts across 53 mazes became distinguishable from ineffective openings, up from 37. The median minimum was two meters per map.

Each map has its own calibration, with 0.001 worst-case error per meter. Selecting the same number by flow magnitude separates 44 targets. Compare saved integer-program lower bounds and chosen sets. Regenerate with cd sparse && node maps.cjs held | python3 minimum.py using NumPy and SciPy. Open [demo.html](demo.html) locally for the interactive example.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `sparse/held.jsonl`.

[Research background / reference implementation](https://pubmed.ncbi.nlm.nih.gov/17069858/)

## 最少需要几只流量计

**图1。** 左图为读数误差±0.001时可分辨的目标数。右图为使用待机电导后，各张图分别标定的最少表数。

待机电导让53张图上可与无效开口区分的双墙捷径从37/203升到203/203。逐图最少表数的中位数为两只。

每张图单独标定，每只表的误差上限为0.001。按大流量挑选相同数量的表可分出44组。脚本核对整数规划下界和选中表数。安装NumPy和SciPy后按上方命令重算。 双击[demo.html](demo.html)可查看交互演示。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`sparse/held.jsonl`。

[研究背景与参考实现](https://pubmed.ncbi.nlm.nih.gov/17069858/)
