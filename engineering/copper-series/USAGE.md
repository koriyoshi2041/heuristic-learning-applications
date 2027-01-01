# Calibrating copper boiling curves

![Calibrating copper boiling curves](figure.png)

On six groups the correction reduced MAE from 0.921 to 0.575 K. On the external Kielce curve it scored 0.958 K against 0.554 K for Rohsenow.

Calibrate on intermediate heat flux, then estimate wall superheat at higher flux. Groups and curves are weighted equally. The evaluation records and research code are in Boiling/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 标定铜面的沸腾曲线

六组平均误差从0.921降至0.575 K。外测Kielce曲线上该式为0.958 K，Rohsenow为0.554 K。

用中等热流定标，外推高热流壁面过热度。各组等权，组内各曲线等权。 评测记录和研究代码在Boiling/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://doi.org/10.1007/s42757-022-0134-x · https://doi.org/10.1016/j.ijthermalsci.2024.109240 · https://doi.org/10.3390/nano12152611 · https://doi.org/10.3390/nano12224032 · https://doi.org/10.3390/nano14030311 · https://handbook.ashrae.org/handbooks/F25/SI/f25_Ch05/f25_Ch05_si.aspx

## Figure · 图示

Calibrate on intermediate heat flux, then estimate wall superheat at higher flux. Groups and curves are weighted equally.

用中等热流定标，外推高热流壁面过热度。各组等权，组内各曲线等权。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
