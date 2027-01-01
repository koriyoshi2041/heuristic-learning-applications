# Forecasting change in English past tense

![Forecasting change in English past tense](figure.png)

Across 49 verbs, the word-weighted RMSE was 0.03650 for the blend, 0.04257 for gradient boosting and 0.04312 for BwS Monte Carlo.

Forecast the next 30 years of usage shares from the preceding 50 years in the same book corpus. Average squared errors within each word across available forecast windows before averaging over words.

**Figure 1.** Each point gives the error across available verbs in one forecast window. The headline metric weights words equally. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://doi.org/10.1515/cllt-2023-0064)

## 预测英语过去式的长期变化

49个动词按词等权计算，混合模型RMSE为0.03650，梯度提升为0.04257，BwS蒙特卡洛为0.04312。

用同一书籍语料中前50年的用法比例预测后30年。先对每个词在可用时间窗中的平方误差取平均，再对各词等权平均并开方。

**图 1.** 各点为当期可用动词上的误差，正文汇总时各词等权。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://doi.org/10.1515/cllt-2023-0064)
