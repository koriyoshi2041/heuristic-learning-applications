# Timing a local edit in Langton loops

![Timing a local edit in Langton loops](figure.png)

**Figure 1.** Every point is a successful edit. The full field at step 151 identifies two distinct outcomes.

Of 8,260 six-cell rotations, 62 produced a comb offspring. In 20 late interventions the entire field outside that child matched the unedited run.

At each step 0–150 we changed the prototype once within a 26 × 10 rectangle. We tested one-cell replacements, neighbor swaps and one-place rotations of horizontal or vertical runs of 3–6 cells excluding state 2. Only nontrivial changes count. None of 274,820 single-cell tests produced any of the four target variants. All successes used six cells. Of these, 42 produced the same field as starting with the comb. The other 20 preserved the original field outside the 15 × 10 child.

At step 110, row 8 and columns 11–16, the edit shifts 104104 to 041041. Only the complete change succeeded among 63 nonempty subsets. The audit cross-checks totals.csv, hits.csv, classified.csv and special.csv. classify.py independently simulates all successful edits using a sparse grid.

Run the offline audit from this directory with Python 3.10+ and its standard library.

```sh
python3 -B check.py
```

For full simulation, place [Langtons-Loops.rule](https://github.com/AlephAlpha/golly/blob/master/Rules/Langtons-Loops.rule) + [Langtons-Loops.rle](https://github.com/AlephAlpha/golly/blob/master/Patterns/Loops/Langtons-Loops.rle) from Golly in this directory. The simulator requires Python 3 and a C++17 compiler.

```sh
python3 -B micro.py > rerun-hits.csv 2> rerun-totals.csv
python3 -B classify.py > rerun-classified.csv
python3 -B special.py > rerun-special.csv
```

[Langton (1984)](https://doi.org/10.1016/0167-2789(84)90256-2)

## 什么时候只改变兰顿环的子代

**图1。** 每个点代表一次命中。第151步的全场比较区分出两种结果。

8,260次六格循环移位中，62次得到梳子型后代。20次较晚干预只改变了孩子，孩子以外的每一格都与对照相同。

每个时刻从原型独立出发，在第0至150步内对26×10区域做一次干预。操作包括单格替换、相邻交换、横向或纵向连续3至6格循环移动一位。长度3至6的片段避开状态2，统计时只计实际发生变化的操作。在274,820次单格试验中，四种目标改型命中数均为零。成功者均为六格移位，其中42次与从一开始就放入梳子型的完整场相同，另20次保留15×10子代矩形外的原场。

第110步将第8行第11至16列的104104改为041041。63种非空改写子集中，仅六格全部改变命中。脚本交叉核对totals.csv、hits.csv、classified.csv和special.csv。classify.py用稀疏格场独立重演所有命中。

在本目录用Python 3.10及以上版本离线复核，仅需标准库。

```sh
python3 -B check.py
```

完整模拟需要Python 3和C++17编译器。将Golly的[Langtons-Loops.rule](https://github.com/AlephAlpha/golly/blob/master/Rules/Langtons-Loops.rule) + [Langtons-Loops.rle](https://github.com/AlephAlpha/golly/blob/master/Patterns/Loops/Langtons-Loops.rle)放入本目录，运行以下命令。

```sh
python3 -B micro.py > rerun-hits.csv 2> rerun-totals.csv
python3 -B classify.py > rerun-classified.csv
python3 -B special.py > rerun-special.csv
```

[Langton (1984)](https://doi.org/10.1016/0167-2789(84)90256-2)
