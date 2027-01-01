# A sudden change in a solar temperature probe

![A sudden change in a solar temperature probe](figure.png)

Probe 10 fell 16.9 °C in twelve minutes. The rolling response ratio crossed 0.5 at 15:38 on 2 April 2020.

Compare the two tracker modules against ambient temperature at one-minute resolution. Times follow the EPRI archive, UTC−5. The evaluation records and research code are in pv/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 光伏测温探头的突变

10号探头十二分钟内下降16.9°C。2020年4月2日15时38分，滚动响应比降至0.5以下。

按一分钟分辨率对照两块跟踪架组件和气温。时间沿用EPRI档案的UTC−5。 评测记录和研究代码在pv/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

EPRI SSRC · https://github.com/epri-dev/PV-Subhourly-Clipping · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · Filtered observations and derived errors / 筛选观测并计算误差

## Figure · 图示

The dashed line marks the first crossing of the response threshold in the illustrated interval.

虚线为图示时段响应首次越过阈值的时刻。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
