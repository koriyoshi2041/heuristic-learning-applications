# Forecast revisions over the ocean

![Forecast revisions over the ocean](figure.png)

The 2022 retrospective RMSE fell from 4.169933 to 4.161871 m/s over 727 starts. FGN reached 4.107158.

We compared forecasts for the same valid time to estimate corrections from later, already available forecasts. The final weighting was frozen at midyear after development on this repeatedly inspected year. The separate July–November ocean trial (306 starts) gave 5.957614 vs 5.957720 m/s, so we kept the previous model. `corrections.py` contains the NumPy regional update on precomputed arrays.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 从预报修订中估计风场误差

2022年727次起报回放，RMSE从4.169933降至4.161871米/秒，FGN为4.107158。

用同一目标日期、不同起报时点且已到达的预报差异估计修正量。末层权重年中固定，开发中多次查看过这一年。另做7至11月306次海洋留出，原方案5.957614，新方案5.957720，因此保留原方案。分区更新见`corrections.py`。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://weatherbench2.readthedocs.io/en/latest/data-guide.html

## Figure · 图示

Positive values mean that the revision reduced error. Each bar uses the same starts for both forecasts.

正值表示修订降低误差。每根柱子比较两种方法在同一批起报时刻的表现。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
