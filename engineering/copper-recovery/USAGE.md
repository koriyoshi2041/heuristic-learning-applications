# Forecast the cooling of oxidized copper

![Forecast the cooling of oxidized copper](figure.png)

With 40 seconds of observations, recovery MAE was 4.41 K against 8.64 K for a single exponential over 330 forecast points.

Leave out each of three heating events in turn. Calibrate on the other two. The plotted time starts at the observed peak. The evaluation records and research code are in recovery/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 预测氧化铜柱的降温

用前40秒观测预测恢复段，330个预测点的平均绝对误差为4.41 K，单指数为8.64 K。

三个升功率事件轮流留出，每次用另外两个定标，时间以已知峰值时刻为零。 评测记录和研究代码在recovery/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://www.mdpi.com/2311-5521/10/11/303

## Figure · 图示

Solid lines are digitized observations and dashed lines are estimates. Color identifies the event.

实线为读图观测，虚线为预测，颜色区分升功率事件。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
