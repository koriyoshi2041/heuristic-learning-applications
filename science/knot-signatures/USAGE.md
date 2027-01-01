# Predicting knot signatures from geometry

![Predicting knot signatures from geometry](figure.png)

Mean accuracy reached 98.20% on ten PNAM splits. On a separate volume-grouped split it reached 91.54% against 88.22% for a local 64-unit model.

After aligning mirror images, the classifier chooses between nearby even integers. On volumes absent from both training and validation, accuracy averaged 91.09% versus 85.96% for released PNAM8 predictions. Grouped results use seed 727. The original data come from [DeepMind](https://github.com/google-deepmind/mathematics_conjectures).


**Figure 1.** All three rows use the public PNAM splits. The lower rows exclude overlapping volumes. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

### Rebuild from source

Fetch the public invariant table. Use NumPy, SciPy, pandas, scikit-learn and XGBoost. The first run fits a grouped model and the second refits ten times on the PNAM protocol.

```sh
cd method
curl -fL https://storage.googleapis.com/maths_conjectures/knot_theory/knot_theory_invariants.csv -o knots.csv
echo '94747c4e68a08a532a74da3472cd7738d0c62c52756dcbddfa6e04bad31fb4b7  knots.csv' | shasum -a 256 -c -
cd advance
python3 -B trial.py group4:727
python3 -B exact_pnam.py
```

[Source and benchmark](https://github.com/nhonphan7/pnam)

## 从几何量预测纽结签名

PNAM十次划分平均准确率98.20%。按体积分组的独立划分上为91.54%，本地64单元模型为88.22%。

镜像对齐后，在邻近的偶数间选择。训练和验证都未出现的体积上，平均准确率91.09%，公开的PNAM8为85.96%。体积分组用种子727。[DeepMind原始数据](https://github.com/google-deepmind/mathematics_conjectures)。


**图 1.** 三行都采用公开PNAM划分，后两行依次排除出现过的体积。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

### 从原始输入重跑

下载公开不变量表，使用NumPy、SciPy、pandas、scikit-learn和XGBoost。先按体积分组训练，再按照PNAM协议训练十次。

```sh
cd method
curl -fL https://storage.googleapis.com/maths_conjectures/knot_theory/knot_theory_invariants.csv -o knots.csv
echo '94747c4e68a08a532a74da3472cd7738d0c62c52756dcbddfa6e04bad31fb4b7  knots.csv' | shasum -a 256 -c -
cd advance
python3 -B trial.py group4:727
python3 -B exact_pnam.py
```

[原始资料与基准](https://github.com/nhonphan7/pnam)
