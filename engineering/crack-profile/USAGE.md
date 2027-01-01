# Predict crack opening along a beam

![Predict crack opening along a beam](figure.png)

Across 1,052 aligned points on four held-out specimens, pivot MAE was 0.03097 mm versus 0.03182 mm for secant extrapolation.

Use two early stages per specimen and the later nominal notch opening. Average errors by crack, stage and beam. The evaluation records and research code are in cracks/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 预测不同高度的裂缝开口

四根留出试件的1,052个对齐测点上，转动模型平均绝对误差为0.03097毫米，割线外推为0.03182毫米。

给定每根试件前两档观测和后续名义缺口开度，按裂缝、阶段、试件逐层等权汇总误差。 评测记录和研究代码在cracks/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://doi.org/10.1038/s41597-026-08662-6 · https://zenodo.org/records/18770146

## Figure · 图示

The dashed line marks exact agreement. The same observations appear in both panels.

两个面板使用相同测量值，虚线表示预测与实测相符。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
