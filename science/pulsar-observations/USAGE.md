# Restore missing pulsar measurements

![Restore missing pulsar measurements](figure.png)

Pooled F1 rose from 0.88804 with eight inputs to 0.92084 with thirty, 0.92598 with physical features and 0.93165 with catalogue information.

Match all rows before extending the inputs with pulse width, period and dispersion information. These arms have different information budgets. Pool the five test folds at a zero threshold. The separate group split is included as a control. Source modules model/align.py and model/confirmed.py require the external UCI and Pulsar Feature Lab archives plus a historical ATNF table for the final comparison.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 补回原始脉冲星观测

八列输入F1为0.88804，三十列为0.92084，加入物理特征达0.92598，另查历史星表达0.93165。

先把两份星表逐行配对，再补回脉宽、周期和色散等量。各组使用的信息量不同。合并五折测试预测，以零为阈值，另附整组留出。原始入口为model/align.py和model/confirmed.py，最后一项另用ATNF历史星表。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://archive.ics.uci.edu/dataset/372/htru2 · https://doi.org/10.6084/m9.figshare.1536472.v1

## Figure · 图示

Grey points show the individual test folds. The diamond pools held-out decisions before computing F1.

灰点为各测试折，菱形为合并所有留出预测后计算的F1。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
