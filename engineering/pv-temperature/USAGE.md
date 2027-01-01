# Temperature gaps between solar modules

![Temperature gaps between solar modules](figure.png)

On the fixed rack the directional rule reduced gap RMSE from 0.796 to 0.670 °C. A tree model scored 0.634 °C.

Fit on earlier years. Pool squared errors over valid minutes, retaining the separate tracker results. The evaluation records and research code are in pv/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 光伏组件间的温差

固定架上，方向项使温差RMSE从0.796降到0.670°C，树模型为0.634°C。

用早期年份拟合，按有效分钟数汇总平方误差，另附跟踪架结果。 评测记录和研究代码在pv/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

EPRI SSRC · https://github.com/epri-dev/PV-Subhourly-Clipping · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · Filtered observations and derived errors / 筛选观测并计算误差

## Figure · 图示

Bars use the available test months in each year on the fixed rack.

各柱使用固定架在该年有记录的测试月份。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
