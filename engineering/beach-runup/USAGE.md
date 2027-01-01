# Wave runup across beaches

![Wave runup across beaches](figure.png)

Site-averaged MAE for two-percent runup fell from 0.4149 m for Stockdon et al. to 0.3736 m.

Use significant wave height, peak period and beach slope. The target is measured above still water level. The evaluation records and research code are in Runup/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 跨海滩的波浪爬高

各海滩等权时，2%超越概率爬高的平均绝对误差从Stockdon公式的0.4149米降至0.3736米。

输入有效波高、峰值周期和滩面坡度，预测相对静水位的爬高。 评测记录和研究代码在Runup/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://doi.org/10.1016/j.coastaleng.2005.12.005 · https://doi.org/10.1016/j.coastaleng.2018.10.006 · https://github.com/chrisleaman/py-wave-runup/tree/6789370e90b7de61b214e613d2c4396908bec75a · https://nhess.copernicus.org/articles/19/2295/2019/ · https://www.sciencedirect.com/science/article/pii/S0378383916301697

## Figure · 图示

Each pair shows two estimates scored on the same beach.

每一对点表示同一海滩上两种公式的误差。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
