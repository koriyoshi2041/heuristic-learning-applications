# Average neighboring seasonal forecasts

![Average neighboring seasonal forecasts](figure.png)

Across 192 season and lead pairs the mean correlation rose from 0.3906 to 0.4067. Seasonal ridge achieved 0.4093.

Keep the issue date fixed when averaging the three neighboring outputs of the published CNN. Score the GODAS labels for 2002–2017 separately at each calendar start and lead of 6–21 months. `century/verify_adjacent.py` records the indexing and fitting procedure with external GODAS and CNN fields.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 相邻季节的厄尔尼诺预报

192组季节和提前量上，平均相关系数从0.3906升到0.4067，分季岭回归为0.4093。

平均三季输出时保持起报日期相同。用2002至2017年的GODAS标签，对每个起始月份和6至21个月的提前量分别计算相关。原始索引和拟合过程见`century/verify_adjacent.py`，需要外部GODAS和CNN预报。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://doi.org/10.1038/s41586-019-1559-7

## Figure · 图示

For each lead, correlate forecasts and observations across years and average over the twelve start months.

每个提前量先按起报月份计算跨年相关系数，再对十二个月取平均。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
