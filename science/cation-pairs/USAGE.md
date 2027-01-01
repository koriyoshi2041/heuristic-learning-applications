# Distinguishing paired ions in double perovskites

![Distinguishing paired ions in double perovskites](figure.png)

Across 918 compounds, AUROC increased from 0.8971 to 0.9548 by keeping descriptors for the two cations separate.

Compare Extra Trees using averaged versus ordered ionic properties and geometric descriptors. Each of 383 element pairs belongs to one fold. The check ranks pooled out-of-fold scores with half credit for ties.

### A geometry baseline on the same folds

We reconstructed six geometric constraints from [Filip and Giustino, PNAS 2018](https://doi.org/10.1073/pnas.1719179115) with fixed radii from the [Bartel data](https://github.com/CJBartel/perovskite-stability/blob/965b8de5b379dde09a6cb1f223ae0f0b9d3ce54e/icsd_A2BBX6.csv). We supplied the geometric features and signed and absolute charge differences to the same classifier. All three fits used labels from the other four folds. The mean descriptors scored 0.8971, geometry with charge differences 0.9212 and the ordered pair 0.9548. These are local AUROCs on a supervised prediction task. [Geometry scores](tables/geometry.csv) use zero-based row numbers from [the paired predictions](tables/pair-cv.csv).

To refit all three models, put the linked `icsd_A2BBX6.csv` in `method/source/`. Run `python3 -B method/geometry_baseline.py` with NumPy, SciPy, pandas and scikit-learn. The recorded run used scikit-learn 1.8.0.

**Figure 1.** Curves use all held-out predictions. Each element pair appears in only one fold. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://github.com/CJBartel/perovskite-stability/tree/965b8de5b379dde09a6cb1f223ae0f0b9d3ce54e)

## 双钙钛矿中的离子配对

918种化合物中，分别保留两个阳离子的特征后，AUROC由0.8971提高到0.9548。

同用极端随机树，比较平均特征与分开表示的有序离子性质和几何特征。383组元素对各自只属于五折中的一折。合并折外概率计算排序，平局计半分。

### 同一批划分上的几何对照

使用[Bartel数据表](https://github.com/CJBartel/perovskite-stability/blob/965b8de5b379dde09a6cb1f223ae0f0b9d3ce54e/icsd_A2BBX6.csv)的固定半径，按[Filip和Giustino，PNAS 2018](https://doi.org/10.1073/pnas.1719179115)重建六条几何约束。把几何特征、有方向和绝对电荷差交给同一种分类器。三种方法都用其余四折的标签训练。平均特征AUROC为0.8971，几何加电荷差为0.9212，按半径大小分列为0.9548。以上为本地有监督预测任务的实测分数。[几何对照表](tables/geometry.csv)的行号按[配对预测表](tables/pair-cv.csv)从零开始计数。

重训三种模型时，将上面的`icsd_A2BBX6.csv`放入`method/source/`，安装NumPy、SciPy、pandas和scikit-learn，运行`python3 -B method/geometry_baseline.py`。本次使用scikit-learn 1.8.0。

**图 1.** 曲线汇总全部折外预测，每个元素对仅属于一折。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://github.com/CJBartel/perovskite-stability/tree/965b8de5b379dde09a6cb1f223ae0f0b9d3ce54e)
