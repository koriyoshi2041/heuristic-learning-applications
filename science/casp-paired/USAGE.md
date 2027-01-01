# Paired CASP15 and CASP16 scores

![Paired CASP15 and CASP16 scores](figure.png)

Mean lDDT rose from 0.8451 to 0.8622 on the CASP15 panel and from 0.8476 to 0.8631 on the CASP16 panel.

Retrospective comparison on selected submissions. Average domain scores within each chain and compare matching entries. Chain scores then receive equal weight within a submission. The two panels contain 81 and 54 submissions respectively.

**Figure 1.** Each point summarizes one submission. Blue indicates a higher paired score. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. This release contains benchmark scores and the evaluation code.

[Source and benchmark](https://predictioncenter.org/casp16/)

## CASP15和CASP16配对得分

CASP15样本上平均lDDT由0.8451升至0.8622，CASP16样本由0.8476升至0.8631。

从已发布的参赛记录选取样本做回顾比较。先将同一条链的各结构域分数平均，再配对比较。每份提交中各链等权。两组分别含81和54份提交。

**图 1.** 每个点对应一份提交，蓝点表示配对得分提高。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。本例收录基准分数和评测代码。

[原始资料与基准](https://predictioncenter.org/casp16/)
