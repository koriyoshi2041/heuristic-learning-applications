# Wetting fronts with different starting times

![Wetting fronts with different starting times](figure.png)

In 24 simulations per condition, continuous starts reduced the mean time ratio t90/t50 from 1.824 to 1.491. Isolated patches gave 2.600.

Simulate expanding circles on a periodic surface. The metric uses the first arrival at every pixel of a 128 × 128 grid. The evaluation records and research code are in fronts/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 润湿前沿的起始时间

每种条件模拟24次。连续出现新起点后，90%与50%覆盖时间比从1.824降至1.491，隔离分区为2.600。

在周期边界上模拟圆形前沿扩张，用128 × 128网格每个像素首次被覆盖的时间计算指标。 评测记录和研究代码在fronts/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://arxiv.org/abs/cond-mat/0506481 · https://pmc.ncbi.nlm.nih.gov/articles/PMC10282574/

## Figure · 图示

Dots represent individual simulations. Horizontal lines show their means.

点为各次模拟，横线为均值。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
