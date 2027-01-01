# Where two candidate knot signatures miss

![Where two candidate knot signatures miss](figure.png)

Among 9,536 short-geodesic cases, the fitted slope missed 124 signatures. Two terms missed 56 and four missed 17. On 7,085 high-volume cases the corresponding counts were 29, 32 and 33.

**Figure 1.** Each marker counts missed answers using exactly two candidates. The short-geodesic and volume holdouts overlap.

Each rule proposes the two even integers bracketing a continuous estimate after mirror alignment. A miss means the observed signature lies outside that pair. This measures coverage before the classifier chooses one answer. Starting from half the natural slope, the second term adds t/(h²+t²), followed by t and t log h, where h and t are the real and imaginary parts of the shortest geodesic’s complex length.

After deduplication, 70,842 rows remain. Group volumes at four decimal places. Hold out the upper and lower volume deciles separately. The third holdout includes the full volume groups of the shortest decile by h. Training excludes the held-out volume groups for each fit. The three test panels can overlap. A subsequent periodic replacement reduced high-volume misses from 33 to 26 and raised short-geodesic misses from 17 to 209.

The offline check reads the lower member of each candidate pair and the aligned target. To refit from the [original table](https://storage.googleapis.com/maths_conjectures/knot_theory/knot_theory_invariants.csv), save it as `method/knots.csv`. From `method/` run the following commands with NumPy, pandas and LightGBM. The first script alone rebuilds the candidate pairs. The other scripts compare classifiers and give additional error diagnostics.

```sh
python3 -B pairs.py knots.csv
python3 -B extrapolate.py knots.csv
python3 -B compare.py knots.csv
python3 -B periodic.py knots.csv
```

## Reproduce the comparison

Run `python3 -B check.py` in this directory with Python 3.10 or later. It uses the standard library and bundled tables. To regenerate the figure, install NumPy and Matplotlib and run `python3 -B plot.py`.

[Source and benchmark](https://github.com/google-deepmind/mathematics_conjectures/blob/main/knot_theory.ipynb)

## 两个纽结签名候选在哪些情况下会漏掉答案

最短测地线组9,536例中，拟合斜率、两项公式和四项公式分别漏掉124、56和17个签名。大体积组7,085例中分别漏掉29、32和33个。

**图 1.** 每个点都使用两个候选，纵轴为漏例数。最短测地线与体积留出组可有交集。

按镜像统一方向后，取连续估计值两侧的偶整数作为候选。真实签名落在二者之外算一次漏例，衡量的是分类器选答案前的覆盖率。第一项用自然斜率的一半，第二项加t/(h²+t²)，再加t和t log h。h和t为最短测地线复长度的实部与虚部。

去重后共70,842行。将体积四舍五入到小数点后四位分组。分别留出体积最高和最低约一成的样本。第三组取h最短的一成对象所在的完整体积组。每次只用其余体积组拟合，不同实验的测试集可重叠。后续周期函数试验将大体积组漏例从33降至26，最短测地线组从17升至209。

离线脚本读取各候选对中的较小值和方向对齐后的目标重计漏例。使用[原始表](https://storage.googleapis.com/maths_conjectures/knot_theory/knot_theory_invariants.csv)时，将文件存成`method/knots.csv`，在`method/`下执行上述命令。第一条只需NumPy和pandas即可重建候选对，后续分类及误差诊断还需LightGBM。

### 复算

在此目录用Python 3.10及以上版本运行`python3 -B check.py`，只需标准库和随附表格。重绘时安装NumPy和Matplotlib，再运行`python3 -B plot.py`。

[来源与基准](https://github.com/google-deepmind/mathematics_conjectures/blob/main/knot_theory.ipynb)
