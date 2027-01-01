# Predicting knot signatures from geometry

![Predicting knot signatures from geometry](figure.png)

Mean accuracy reached 98.20% across ten PNAM training splits. On a separate volume-grouped split it reached 91.54% against 88.22% for a local 64-unit model.

After aligning mirror images, the classifier chooses between nearby even integers. On volumes absent from both training and validation, accuracy averaged 91.09% versus 85.96% for released PNAM8 predictions. Grouped results use seed 727. The original data come from [DeepMind](https://github.com/google-deepmind/mathematics_conjectures).

### Two published comparisons

[Davies et al., Nature 2021](https://www.nature.com/articles/s41586-021-04086-x) reported 78% accuracy. On the 30,469 test rows of the [public notebook](https://github.com/google-deepmind/mathematics_conjectures/blob/main/knot_theory.ipynb), three local runs of its full-input network scored 81.08–81.65%. Training a similar network for up to 10,000 steps and selecting by validation loss gave 93.65–94.07%. The four-term formula alone got 26,978 right (88.54%). Adding its four terms to the 17 inputs of a boosted tree got 29,255 right (96.02%). Of the test rows, 23,218 repeat all 17 inputs of a training row. The separate 8,838-row test above groups deduplicated data by volume rounded to four decimals.

[Phan et al., NeurIPS 2026, Table 1](https://arxiv.org/pdf/2611.10186#page=8) report 95.9 ± 0.1% for PNAM64. The [published protocol](https://github.com/nhonphan7/pnam/blob/51963eb4923646f8174bab6ba26945ce25e7aa22/src/examples/knot_theory_classif.py) fixes 48,750 test rows and varies the training and validation subsets ten times. On this split, our two-candidate method averaged 98.20%. Using the authors’ released PNAM8 weights we measured 93.64%. For the same 5,821 test rows with volume absent from both training and validation, the two scores were 91.09% and 85.96%.

[Notebook hits](tables/notebook-hits.csv) groups rows by the exact match flags and each model’s binary correctness. The last column counts rows in each group. [Paired PNAM results](tables/pnam-paired.csv) counts joint and separate successes per fit. The offline check sums both tables. The two paper scores come from the linked publications.

**Figure 1.** All three rows use the public PNAM splits. The lower rows exclude overlapping volumes. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

### Rebuild from source

Fetch the public invariant table. Use NumPy, SciPy, pandas, scikit-learn, XGBoost and LightGBM. Run the formula and tree on the notebook split, fit the volume-grouped model, then refit ten times on the PNAM protocol.

```sh
cd method
curl -fL https://storage.googleapis.com/maths_conjectures/knot_theory/knot_theory_invariants.csv -o knots.csv
echo '94747c4e68a08a532a74da3472cd7738d0c62c52756dcbddfa6e04bad31fb4b7  knots.csv' | shasum -a 256 -c -
python3 -B official.py
cd advance
python3 -B trial.py group4:727
python3 -B exact_pnam.py
```

[Source and benchmark](https://github.com/nhonphan7/pnam)

## 从几何量预测纽结签名

PNAM十次训练划分平均准确率98.20%。按体积分组的独立划分上为91.54%，本地64单元模型为88.22%。

镜像对齐后，在邻近的偶数间选择。训练和验证都未出现的体积上，平均准确率91.09%，公开的PNAM8为85.96%。体积分组用种子727。[DeepMind原始数据](https://github.com/google-deepmind/mathematics_conjectures)。

### 两组已发表研究的对照

[Davies等，Nature 2021](https://www.nature.com/articles/s41586-021-04086-x)报告准确率78%。按[公开程序](https://github.com/google-deepmind/mathematics_conjectures/blob/main/knot_theory.ipynb)留出的30,469行，完整输入网络本地重跑三次得到81.08%至81.65%。相似网络训练至10,000步并按验证损失选模型，得到93.65%至94.07%。四项公式猜对26,978行（88.54%）。给提升树的17项原测量再加上公式中的四项，猜对29,255行（96.02%）。其中23,218行的全部输入在训练中出现过。上面的另一次8,838行测试先去重，再按体积四舍五入到小数点后四位分组。

[Phan等，NeurIPS 2026表1](https://arxiv.org/pdf/2611.10186#page=8)给出PNAM64的准确率为95.9 ± 0.1%。[公开程序](https://github.com/nhonphan7/pnam/blob/51963eb4923646f8174bab6ba26945ce25e7aa22/src/examples/knot_theory_classif.py)固定48,750行测试集，重新划分训练和验证集十次。我们的两候选方法平均98.20%，用作者公开的PNAM8权重实测93.64%。只看训练和验证中都未出现过该体积的5,821行，分别为91.09%和85.96%。

[原划分命中表](tables/notebook-hits.csv)按输入是否重复、体积是否见过、各方法答对与否分组，末列为各组行数。[PNAM配对表](tables/pnam-paired.csv)记录每次拟合时双方各自和共同答对的数量。离线检查汇总两张表，两篇论文的报告值见原文。

**图 1.** 三行都采用公开PNAM划分，后两行依次排除出现过的体积。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

### 从原始输入重跑

下载公开不变量表，使用NumPy、SciPy、pandas、scikit-learn、XGBoost和LightGBM。依次运行原划分上的公式与树模型、体积分组模型，再按照PNAM协议训练十次。

```sh
cd method
curl -fL https://storage.googleapis.com/maths_conjectures/knot_theory/knot_theory_invariants.csv -o knots.csv
echo '94747c4e68a08a532a74da3472cd7738d0c62c52756dcbddfa6e04bad31fb4b7  knots.csv' | shasum -a 256 -c -
python3 -B official.py
cd advance
python3 -B trial.py group4:727
python3 -B exact_pnam.py
```

[原始资料与基准](https://github.com/nhonphan7/pnam)
