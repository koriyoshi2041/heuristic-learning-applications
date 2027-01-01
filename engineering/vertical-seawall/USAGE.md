# Overtopping at a vertical seawall

![Overtopping at a vertical seawall](figure.png)

On digitized flume observations, log₁₀ RMSE fell from 0.651 for EurOtop to 0.541 for mixed decay.

Use the marks from Fig. 6 as approximate observations of dimensionless overtopping discharge. The evaluation records and research code are in Seawall/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 直立海堤的越浪量

在读图取得的水槽记录上，混合衰减式的常用对数RMSE为0.541，EurOtop为0.651。

从图6读取无量纲越浪流量，读图值为近似观测。 评测记录和研究代码在Seawall/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://doi.org/10.1016/j.coastaleng.2021.103889 · https://doi.org/10.1016/j.coastaleng.2024.104689 · https://overtopping-manual.com/eurotop/neural-networks-and-databases/ · https://www.overtopping-manual.com/assets/downloads/EurOtop_II_2018_Final_version.pdf

## Figure · 图示

Use the marks from Fig. 6 as approximate observations of dimensionless overtopping discharge.

从图6读取无量纲越浪流量，读图值为近似观测。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
