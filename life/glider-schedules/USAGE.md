# Faster single-launch spaceship synthesis

![Faster single-launch spaceship synthesis](figure.png)

**Figure 1.** Each pair uses the same staged layout and glider count. The first two layouts come from Catagolue.

Retiming the same 31 gliders shortened Orion 2 synthesis from 339 to 241 generations. A 16-glider ship entered its period after 96 generations versus 134.

The baseline is the fastest tested uniform delay per layout. The new schedules vary individual arrivals. The checker evolves each released launch directly under B3/S23. The staged designs are from May13, [Catagolue Orion 2](https://catagolue.hatsya.com/textsamples/xq4_xe3a1zx8e705d4q2cz361/b3s23/synthesis) and [Goldtiger997’s 25-cell ship](https://catagolue.hatsya.com/textsamples/xq3_16614e8o4aa82cc2/b3s23/synthesis).

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `fixed.csv`, `nonnegative.csv`, `summary.csv`.

[Research background / reference implementation](https://conwaylife.com/forums/viewtopic.php?p=228569#p228569)

## 一次发射的飞船合成时序

**图1。** 每组保持原分步构造和滑翔机数量相同，只调整到达时序。前两个构造来自Catagolue。

保持31架滑翔机不变，调整时序将Orion 2合成从339代缩至241代。另一艘使用16架滑翔机的飞船从134代缩到96代。

基线为同一布局试过的最快等间隔方案。新方案分别调整各批次。校验器从发射布局直接按B3/S23演化。原分步设计来自May13、Catagolue版Orion 2和Goldtiger997的25格飞船，来源见上方链接。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`fixed.csv`, `nonnegative.csv`, `summary.csv`。

[研究背景与参考实现](https://conwaylife.com/forums/viewtopic.php?p=228569#p228569)
