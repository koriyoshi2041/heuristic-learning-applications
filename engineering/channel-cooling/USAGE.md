# Cooling curves in two microchannel devices

![Cooling curves in two microchannel devices](figure.png)

Across 11 events the normalized shape error was 2.70% for a Gaussian decay, 3.69% for a clipped line and 7.16% for the earlier power law.

Shape recovery uses the known peak, final reference and half-time. With only five early frames the clipped line did better. A separate cross-device prior was tested under its own timing convention. The evaluation records and research code are in boiling/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 两台微通道装置上的降温曲线

11个事件中，高斯衰减的归一化曲线误差为2.70%，截断直线为3.69%，早期幂律为7.16%。

形状复原给出峰值、末段基准和半衰时间。仅给前五帧时截断直线更准。跨装置先验另按对应时间网格检验。 评测记录和研究代码在boiling/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://mountainscholar.org/items/0372b81f-fcd9-4a60-b9c4-17629534488b/full

## Figure · 图示

The vertical scale divides the temperature above the reference by the full peak-to-reference difference.

纵坐标为高于末段基准的温差除以峰值与基准的温差。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
