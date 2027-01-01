# How much load remains after a diagonal crack?

![How much load remains after a diagonal crack?](figure.png)

Across eight paired series, about 80% of the peak shear gap developed after cracking. An exploratory refit scored 17.53% MAPE versus 22.55% for Niwa.

The strain-only transfer scored 30.56%. The reserve model was revised after inspecting the 32 specimens. The evaluation records and research code are in beam3/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 斜裂后还能承受多少荷载

八组配对中，约80%的峰值差在斜裂后出现。探索性重拟合的MAPE为17.53%，Niwa为22.55%。

仅用应变的跨研究测试误差为30.56%。查看这32根梁后重新设计了储备项。 评测记录和研究代码在beam3/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://doi.org/10.3151/jact.6.45 · https://doi.org/10.3151/jact.14.229

## Figure · 图示

For each series the bar height is the difference between the low and high shrinkage groups divided by the former peak.

每组柱高为低收缩与高收缩的峰值差除以低收缩峰值。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
