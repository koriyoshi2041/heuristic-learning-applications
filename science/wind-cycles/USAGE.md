# Two forecast cycles for one target

![Two forecast cycles for one target](figure.png)

At 730 additional 06/18 UTC starts the fixed rule reduced FGN day-ten RMSE from 4.13035 to 4.11794 m/s. The online latitude model reached 4.11741.

The new forecast and the previous cycle predict the same target. Combine large-scale anomalies with weights 0.78 and 0.20, then combine the residuals with 0.56 and 0.24. The first two samples of start times cover 00/12 UTC. The extra starts were retrieved after fixing the rule and overlap the same year of weather. Each record stores global area-weighted squared vector error for 10 m wind.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 同一目标时刻的前后两轮预报

新增730次06和18时UTC起报上，固定公式将FGN十天风场RMSE从4.13035降至4.11794米/秒。按纬度在线更新达到4.11741。

对齐两轮预报的目标时刻。大尺度风距平按0.78、0.20组合，残差按0.56、0.24组合。前两组为UTC 00和12时起报。固定公式后再读同年06和18时起报，两组覆盖相同的天气过程。逐次记录为全球面积加权的10米风矢量平方误差。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://weatherbench2.readthedocs.io/en/latest/evaluation.html

## Figure · 图示

Each curve compares the cumulative RMSE to the latest forecast alone, starting at 30 observations.

曲线从第30次起报开始，显示相对只用最新预报的累计RMSE降幅。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
