# Rediscover two orbital periods

![Rediscover two orbital periods](figure.png)

The first 37 and 160 velocities gave 4.22897 d for 51 Peg b and 11.18468 d for Proxima b. Refitting lowered 51 Peg RMSE from 39.41 to 12.76 m/s.

The rule fits a sinusoid with observing offsets. Compare the same 116 later ELODIE records, once with fixed parameters and once refitting on earlier batches. The second setting has access to more measurements. Original acquisition and fit scripts are source.py, challenge.py and online.py, in that order (NumPy, SciPy, pandas, requests, external tables).

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 从视向速度找回两颗行星的周期

用37次和160次观测分别找回飞马座51b的4.22897天和比邻星b的11.18468天周期。分批重估让飞马座51后续速度误差从39.41降到12.76米/秒。

拟合带观测偏置的正弦曲线。对后续同一批116次ELODIE记录，比较固定参数与用之前各批次重新拟合的结果。后者可以读到逐步增加的观测。原始数据入口和拟合脚本依次是source.py、challenge.py和online.py。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://doi.org/10.1038/378355a0 · https://doi.org/10.1038/nature19106

## Figure · 图示

Both series use the same 116 later observations of 51 Pegasi.

两列残差来自飞马座51相同的116次后续观测。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
