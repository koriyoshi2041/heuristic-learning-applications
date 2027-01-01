# Ten-day wind from past weather

![Ten-day wind from past weather](figure.png)

Global vector RMSE was 4.956 and 4.929 m/s in 2020 and 2022. GraphCast scored 5.161 and 5.194, Pangu 5.502 and 5.539.

For each component, add one tenth of the last 14 days of wind anomalies to the seasonal prediction. The seasonal baseline alone scores 4.960 and 4.937. We developed on 2018. Each row contains an area-weighted squared error summed over the two 10 m wind components at 240 h, after conservative regridding to 5.625°. Average over starts, then take the square root. This target rewards a smooth forecast. See `predict.py` for the scalar rule and `other.py` for the NumPy workflow with external WeatherBench arrays.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 只看历史风况的十天预报

2020、2022年全球风矢量RMSE为4.956和4.929米/秒，GraphCast为5.161和5.194，盘古为5.502和5.539。

把最近14天风况距平的十分之一加到目标日期的季节常态上。只用常态是4.960和4.937。2018年用于开发。每行是一次起报后240小时、5.625°网格上的10米风两分量面积加权平方误差之和。先对起报取平均再开方。这个指标对平滑预报有利。单点规则见`predict.py`，完整场的NumPy实现见`other.py`，需要外部WeatherBench数组。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://weatherbench2.readthedocs.io/en/latest/data-guide.html

## Figure · 图示

Each point pools squared wind errors across all starts in one month before taking the square root.

每月先汇总各次起报的风场均方误差，再开平方。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。

## Regional errors · 各地误差

![Difference in ten-day wind error between the history rule and GraphCast](02-wind.png)

[Grid scores](wind-grid.csv) pool the 1,459 forecast starts in 2020 and 2022. Each cell shows the rule’s vector RMSE minus GraphCast’s for 10 m wind at 240 hours. Blue favors the rule and orange favors GraphCast. Both ends of the scale saturate at 1.5 m/s in magnitude. Coastlines follow [Natural Earth](https://www.naturalearthdata.com/).

[格点结果](wind-grid.csv)汇总2020和2022年共1,459次起报。每个格点用历史规则的十天后10米风矢量均方根误差减去GraphCast的误差。蓝色表示历史规则误差较小，橙色表示GraphCast误差较小。色标在正负1.5米/秒处饱和。海岸线来自[Natural Earth](https://www.naturalearthdata.com/)。
