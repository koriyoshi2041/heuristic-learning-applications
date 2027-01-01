# Distinguishing paired ions in double perovskites

![Distinguishing paired ions in double perovskites](figure.png)

Across 918 compounds, AUROC increased from 0.8971 to 0.9548 by keeping descriptors for the two cations separate.

Compare Extra Trees using averaged versus ordered ionic properties and geometric descriptors. Each of 383 element pairs belongs to one fold. The check ranks pooled out-of-fold scores with half credit for ties.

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

**图 1.** 曲线汇总全部折外预测，每个元素对仅属于一折。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://github.com/CJBartel/perovskite-stability/tree/965b8de5b379dde09a6cb1f223ae0f0b9d3ce54e)
