# Two replicating lineages meet

![Two replicating lineages meet](figure.png)

**Figure 1.** Each row covers the same 203 placements. In a mixed encounter the comb alone copied successfully at 199 positions.

In 199 of 203 placements only the comb lineage copied through round eight. With two combs both stopped in all 203 placements. Erasing one tip at step 144 rescues the opposite lineage in the reference configuration.

In the same placement grid two straight lineages both pass all 203 cases at round eight. The output pair is ordered lower then upper. A complete window has 150 matching cells. For simulation, place the Golly files [Langtons-Loops.rule](https://github.com/AlephAlpha/golly/blob/master/Rules/Langtons-Loops.rule) + [Langtons-Loops.rle](https://github.com/AlephAlpha/golly/blob/master/Patterns/Loops/Langtons-Loops.rle) in this directory. Install NumPy and run python3 prepare-lineages.py && cd 相遇 && c++ -O3 -std=c++17 sweep.cpp -o sweep && ./sweep.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `相遇/meet-results.csv`, `相遇/results.json`.

[Research background / reference implementation](https://doi.org/10.1016/0167-2789(84)90256-2)

## 两条复制谱系相遇

**图1。** 每行复用相同的203个位置。两种形态相遇时，199个位置只有梳状谱系成功复制。

在203个位置里有199个仅梳状谱系到第八轮仍完整复制。换成两条梳状谱系，203个位置均双双受阻。示例中第144步擦掉一格可让对侧恢复复制。

同一批位置上两条直线谱系的203组都通过第八轮。输出先下后上，150格匹配代表完整复制。 重演时把Golly文件[Langtons-Loops.rule](https://github.com/AlephAlpha/golly/blob/master/Rules/Langtons-Loops.rule) + [Langtons-Loops.rle](https://github.com/AlephAlpha/golly/blob/master/Patterns/Loops/Langtons-Loops.rle)放入本目录，安装NumPy后按上方命令运行。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`相遇/meet-results.csv`, `相遇/results.json`。

[研究背景与参考实现](https://doi.org/10.1016/0167-2789(84)90256-2)
