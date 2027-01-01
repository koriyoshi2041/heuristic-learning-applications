# Infer a cooling axis with eight pairs

![Infer a cooling axis with eight pairs](figure.png)

The inferred axis agreed with the expected direction in 29 of 31 fixed-array months and 31 of 36 tracker months.

Select eight pairs from the first fourteen days of monthly weather records before reading the temperature labels. Use months before 2020. The evaluation records and research code are in pv/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 用八对读数辨认风冷主轴

主轴方向在固定架31个月中有29个月、跟踪架36个月中有31个月与预期相符。

按每月前十四天的天气选择八对时刻后读取温度标签，使用2020年前的月份。 评测记录和研究代码在pv/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

EPRI SSRC · https://github.com/epri-dev/PV-Subhourly-Clipping · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · Filtered observations and derived errors / 筛选观测并计算误差

## Figure · 图示

Each point is one month. The diagonals separate dominant east–west and north–south components.

每点为一个月。对角线划分东西向与南北向分量占优的区域。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
