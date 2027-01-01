# Predicting a mouse’s next choice after a miss

![Predicting a mouse’s next choice after a miss](figure.png)

Across 9,920 choices by five held-out mice, accuracy rose from 70.37% to 71.55%.

The predictor keeps separate left and right biases and updates them after observing the next action. Compare the same rule with those updates disabled. Sessions restart from an empty history. The Brier score averages squared probability errors.


**Figure 1.** Each row compares fixed and online predictors on the same mouse. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

### Rebuild from source

Place [the behavior archive](https://doi.org/10.5061/dryad.jq2bvq8fp) in `method/`. Use NumPy 2, SciPy and pandas. The extractor checks the table digest before loading.

```sh
cd method
python3 -B extract.py hattori_datasets_behavior.zip
python3 -B rl.py
python3 -B evaluate.py
```

[Source and benchmark](https://doi.org/10.1016/j.cell.2019.04.027)

## 小鼠落空后会换边吗

五只留出小鼠的9,920次选择中，准确率从70.37%提高到71.55%。

预测器分开记录左右两边的预测偏差，在看到下一次选择后更新，每场清零。与关闭更新的同一规则比较，同时计算预测概率与结果之间的均方误差。


**图 1.** 每行比较同一只小鼠上的固定规则和在线更新。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

### 从原始输入重跑

从[行为数据归档](https://doi.org/10.5061/dryad.jq2bvq8fp)下载压缩包放进`method/`，使用NumPy 2、SciPy和pandas。读取前先检查表的摘要值。

```sh
cd method
python3 -B extract.py hattori_datasets_behavior.zip
python3 -B rl.py
python3 -B evaluate.py
```

[原始资料与基准](https://doi.org/10.1016/j.cell.2019.04.027)
