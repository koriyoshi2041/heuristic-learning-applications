# Inherited spacing in Langton loops

![Inherited spacing in Langton loops](figure.png)

**Figure 1.** Each moving front matches all 150 cells at every marked round. Closed core counts diverge over the same 1,963 steps.

Five of 330 gap allocations replicated at step 151. Three lineages copied the complete 150-cell window every 151 steps, yet contained 249, 14 and 1 closed cores at step 1,963.

The control retains the same symbol inventory. In the raw lineage tables, columns 1, 3 and 5 are time, closed cores and matched cells at the moving front. For simulation, place the Golly files [Langtons-Loops.rule](https://github.com/AlephAlpha/golly/blob/master/Rules/Langtons-Loops.rule) + [Langtons-Loops.rle](https://github.com/AlephAlpha/golly/blob/master/Patterns/Loops/Langtons-Loops.rle) in this directory. Install NumPy and run python3 verify-330.py && python3 verify-inheritance.py.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `lin-4.csv`, `lin-6.csv`, `lin-8.csv`, `mutation-results.json`, `spacing-results.json`.

[Research background / reference implementation](https://doi.org/10.1016/0167-2789(84)90256-2)

## 兰顿环里的可遗传间距

**图1。** 每轮前沿均有150格完整匹配。在同样的1,963步中，闭合核心数逐渐分化。

330种间距安排中有5种在151步复制。三条谱系每151步都完整匹配150格，到1,963步却分别有249、14、1个闭合核心。

保持符号数量相同，只变间距。谱系表第1、3、5列分别为时间、闭合核心数、前沿匹配格数。 重演时把Golly文件[Langtons-Loops.rule](https://github.com/AlephAlpha/golly/blob/master/Rules/Langtons-Loops.rule) + [Langtons-Loops.rle](https://github.com/AlephAlpha/golly/blob/master/Patterns/Loops/Langtons-Loops.rle)放入本目录，安装NumPy后按上方命令运行。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`lin-4.csv`, `lin-6.csv`, `lin-8.csv`, `mutation-results.json`, `spacing-results.json`。

[研究背景与参考实现](https://doi.org/10.1016/0167-2789(84)90256-2)
