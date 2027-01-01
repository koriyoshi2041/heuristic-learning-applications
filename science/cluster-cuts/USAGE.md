# Which gaps separate clusters?

![Which gaps separate clusters?](figure.png)

Across 29 artificial shape datasets, mean adjusted Rand index reached 0.8212 versus 0.780 for Genie and 0.586 for longest-edge cuts.

Given the cluster count, rank candidate cuts by edge length times the smaller component size raised to 0.4. Evaluate FCPS and WUT shapes with up to 5,000 points using labels0, after selection on eight SIPU shapes. Genie uses a Gini threshold of 0.5.


**Figure 1.** The diagonal marks equal adjusted Rand indices. Blue marks higher scores for size-weighted cuts. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

### Rebuild from source

Copy the `sipu/`, `wut/` and `fcps/` directories from the pinned benchmark into `method/`. Use NumPy, SciPy, pandas, scikit-learn and genieclust.

```sh
cd method
export OMP_NUM_THREADS=1
python3 -B peaks.py dev
python3 -B peaks.py test
python3 -B robust.py
python3 -B order.py
```

[Source and benchmark](https://github.com/gagolews/clustering-data-v1/tree/1f187014a812470156d0c7443c33adc077b8c130)

## 怎样判断哪段间隙值得切开

在29个人工图形数据集上，平均调整兰德指数为0.8212，Genie为0.780，按最长边切分为0.586。

给定簇数，用边长乘接通前较小一团点数的0.4次方排序。用八个SIPU样本选参，在FCPS和WUT中至多5,000点的样本上按labels0评分。Genie的基尼阈值为0.5。


**图 1.** 对角线表示调整兰德指数相等，蓝点表示规模加权切分得分更高。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

### 从原始输入重跑

将基准指定版本的`sipu/`、`wut/`和`fcps/`放入`method/`。使用NumPy、SciPy、pandas、scikit-learn和genieclust。

```sh
cd method
export OMP_NUM_THREADS=1
python3 -B peaks.py dev
python3 -B peaks.py test
python3 -B robust.py
python3 -B order.py
```

[原始资料与基准](https://github.com/gagolews/clustering-data-v1/tree/1f187014a812470156d0c7443c33adc077b8c130)
