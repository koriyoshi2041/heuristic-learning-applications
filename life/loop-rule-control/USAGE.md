# Inheritance and the update rule for unlisted neighborhoods

![Inheritance and the update rule for unlisted neighborhoods](figure.png)

**Figure 1.** Each square indicates a perfect copy. The lower panel measures the column above x = 19 in the same two edited fields.

Both rules copied the altered 150-cell pattern exactly for 13 rounds. At step 1,963 the residual pillar measured 838 cells under the Golly rule and zero under the clearing rule.

Both runs keep all 219 explicit transitions and their rotations. For unlisted neighborhoods Golly retains the center state. The control writes zero. At step 110 we rotate six cells in row 8 from 104104 to 041041. At step 151 both edited fields still match their controls everywhere outside the first child. Both unedited controls continue to copy the prototype.

The audit compares the four trajectories in results.csv. The first affected nonzero center occurs at step 287, at (19, 1) with center, north, east, south and west states 5, 2, 2, 1, 0. The following update retains 5 or writes 0.

Run the offline audit from this directory with Python 3.10+ and its standard library.

```sh
python3 -B check.py
```

For full simulation, place [Langtons-Loops.rule](https://github.com/AlephAlpha/golly/blob/master/Rules/Langtons-Loops.rule) + [Langtons-Loops.rle](https://github.com/AlephAlpha/golly/blob/master/Patterns/Loops/Langtons-Loops.rle) from Golly in this directory. The simulator requires Python 3 and a C++17 compiler.

```sh
python3 -B loader.py > rerun.csv
diff -u results.csv rerun.csv
```

[Langton (1984)](https://doi.org/10.1016/0167-2789(84)90256-2)

## 复制前沿与缺省更新规则

**图1。** 每个方块代表一次完整复制。下图测量同一对干预格场中x=19处向上延伸的柱高。

两套规则下，改变后的150格图案都连续13轮完整复制。第1,963步，Golly规则下残余柱高838格，清空规则下为零。

两次实验都保留219条显式规则及其旋转形式。对未列出的邻域，Golly保留中心状态，对照规则写零。第110步将第8行六格104104循环移动为041041。到第151步，两种规则下首个孩子以外的场都与各自对照逐格相同。未干预组始终复制原型。

脚本核对results.csv中的四条轨迹。第287步，位置(19,1)出现首个受缺省规则影响的非零中心。中心、北、东、南、西依次为5、2、2、1、0。下一步分别保留5或写入0。

在本目录用Python 3.10及以上版本离线复核，仅需标准库。

```sh
python3 -B check.py
```

完整模拟需要Python 3和C++17编译器。将Golly的[Langtons-Loops.rule](https://github.com/AlephAlpha/golly/blob/master/Rules/Langtons-Loops.rule) + [Langtons-Loops.rle](https://github.com/AlephAlpha/golly/blob/master/Patterns/Loops/Langtons-Loops.rle)放入本目录，运行以下命令。

```sh
python3 -B loader.py > rerun.csv
diff -u results.csv rerun.csv
```

[Langton (1984)](https://doi.org/10.1016/0167-2789(84)90256-2)
