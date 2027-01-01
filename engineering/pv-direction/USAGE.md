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

## Rebuild from source data · 从源数据重跑

Run in a working copy of this case. The scripts write new tables in place. Install curl, cc, NumPy, pandas, SciPy, pyarrow. Keep [pv-temperature](../pv-temperature/USAGE.md) next to this case. The script reuses `../pv-temperature/pv/panels.npz` or fetches and verifies the seven EPRI archives to build it. It selects eight time pairs and recomputes the monthly directions before running the offline check.

在本案例的工作副本中运行，脚本会重新生成同名表格。依赖为curl, cc, NumPy, pandas, SciPy, pyarrow。保留同级目录[pv-temperature](../pv-temperature/USAGE.md)。脚本复用`../pv-temperature/pv/panels.npz`，首次生成时会下载并校验七份EPRI压缩包。脚本选择八对时刻并重算每月方向，随后运行离线复核。

```sh
python3 -B rebuild.py
```
