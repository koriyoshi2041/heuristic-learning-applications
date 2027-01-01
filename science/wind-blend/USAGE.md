# Combine archives without the three comparison forecasts

![Combine archives without the three comparison forecasts](figure.png)

At day ten the blend scored 4.196 vs GenCast 4.234 in 2020 and 4.227 vs Aurora 4.504 in 2022. FGN scored 4.107 in 2022.

The weights in `predict.py` use other archived products and seasonal anomalies. The inputs available in the two years differ. C denotes the GenCast ensemble mean, A Aurora and F FGN. All three are excluded from no_leader. Each row is the global vector MSE in m²/s² for one start. This is a multi-model comparison. The archival NumPy path in `rematch/` requires external grids.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 排除三家对照模型的风场组合

十天风预报2020年4.196，对照GenCast为4.234。2022年4.227，Aurora为4.504，FGN为4.107。

按年份可用产品组合其他存档预报，权重见`predict.py`。C是GenCast集合均值，A是Aurora，F是FGN。no_leader的输入排除了这三家。每行是一次起报的全球风矢量均方误差。多模型组合与单模型的计算量不同。`rematch/`中的原程序依赖外部网格。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://weatherbench2.readthedocs.io/en/latest/data-guide.html

## Figure · 图示

Each point pools squared wind errors across all starts in one month before taking the square root.

每月先汇总各次起报的风场均方误差，再开平方。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
