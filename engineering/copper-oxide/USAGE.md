# When oxidation changes the cooler surface

![When oxidation changes the cooler surface](figure.png)

Four calibration points per surface gave high-flux contrast MAEs of 0.81 and 1.30 K on the two porous geometries.

Fit a constant offset and a heat-flux term to the paired temperature difference, then score four higher fluxes per geometry. The evaluation records and research code are in boiling/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 氧化前后散热优势的反转

每种结构用四个点定标，两种微孔结构在高热流段的温差平均绝对误差分别为0.81和1.30 K。

拟合温差的常数项和随热流变化的项，再预测每种结构的四个更高热流点。 评测记录和研究代码在boiling/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://www.mdpi.com/2311-5521/10/11/303

## Figure · 图示

The points are temperature differences at equal heat flux on paired surfaces.

点表示相同热流下两种表面的温差。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
