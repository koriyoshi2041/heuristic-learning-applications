# Forecasting Proxima Centauri’s radial velocity

![Forecasting Proxima Centauri’s radial velocity](figure.png)

Across 144 NIRPS forecasts, RMSE was 1.104 m/s for the blend, 1.113 for an 80-day exponential model and 1.263 for a quasi-periodic model.

Estimate the orbit from pre-2016 observations. Beginning after five observations on the new instrument, use previous residuals to update forecasts. Combine seven timescale models (70%) with a short- and long-term correction (30%). This mixture was tested after inspecting earlier results. The block interval against the exponential model crosses zero. The evidence-weighted reference scores 1.10385 m/s.

**Figure 1.** The running root mean square error is calculated from all NIRPS residuals through each forecast. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://www.nature.com/articles/nature19106)

## 比邻星径向速度预测

144次NIRPS预测中，固定混合的RMSE为1.104米/秒，80天指数模型为1.113，准周期模型为1.263。

从2016年前的观测估计轨道。新仪器前五次观测后逐次预测，每次用此前的残差更新。七种时间尺度模型占70%，长短期修正占30%。该混合是在查看前一轮结果后追加的，与指数模型差值的分块区间跨零。按证据加权的对照为1.10385米/秒。

**图 1.** 逐次累积计算截至该次预测为止所有NIRPS残差的均方根误差。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://www.nature.com/articles/nature19106)
