# Indian Ocean corrections for winter ENSO forecasts

![Indian Ocean corrections for winter ENSO forecasts](figure.png)

Across eight winters, the Indian Ocean correction raised correlation from 0.562 to 0.782 and reduced RMSE from 0.995 to 0.650 °C. The frozen full rule scored 0.432 correlation.

**Figure 1.** Observed and forecast winter anomalies appear at left. Each seasonal correlation at right uses eight forecasts.

The model projects water temperatures in 24 regions from three input months. A weighted sum of standardized Indian Ocean features corrects the projected Niño 3.4 anomaly. The July forecast targets December through February at a lead of 18 months. Years denote December, from 2018 through 2025. The corrected forecast got the sign right six times versus three for the uncorrected projection. Omitting winter 2023 reduces its correlation to 0.442.

The Indian Ocean variant was chosen after looking at the eight winters. Forecasts for three later seasons were saved before scoring. Correlation improved for January–March and February–April, then fell from 0.412 to 0.369 in March–May. These seasons share issue dates and some target months.

The offline check recomputes the Indian Ocean adjustment from each standardized feature and its weight, starting with the archived uncorrected projection. It compares the saved seasonal forecasts with the scored records. The implementation in `method/` uses CMIP5 simulations and SODA for coefficient estimation, [GODAS](https://ftp.cpc.ncep.noaa.gov/godas/monthly/) ocean fields for forecast input and [ERSSTv6](https://downloads.psl.noaa.gov/Datasets/noaa.ersst.v6/sst.mnmean.nc) for verification. Full model fitting uses external grids and intermediate arrays including `CMIP5_compact.npz` and `CMIP5_map.npy`.

## Reproduce the comparison

Run `python3 -B check.py` in this directory with Python 3.10 or later. It uses the standard library and bundled tables. To regenerate the figure, install NumPy and Matplotlib and run `python3 -B plot.py`.

[Source and benchmark](https://zenodo.org/records/8067393)

## 用印度洋信号校正冬季厄尔尼诺预报

八个冬季中，单加印度洋修正后，相关系数由0.562升到0.782，均方根误差从0.995降至0.650°C。先前冻结的完整规则相关为0.432。

**图 1.** 左图为实测与预报冬季距平，右图每季用八次预报计算相关。

模型从三个月的海温出发，推演24个海区的温度，再将标准化的印度洋特征加权求和，校正Niño 3.4距平。7月起报，提前18个月预测12月至次年2月。按12月所在年份标记2018至2025年。修正后冷暖方向对6次，基础推演对3次。去掉2023年冬季后，修正模型的相关降至0.442。

看过八个冬季的结果后选定印度洋方案。相邻三季均先保存预测再计分。1至3月和2至4月相关提高，3至5月从0.412降到0.369。这些季节共用起报时间，目标月份也有重叠。

离线检查从基础预报开始，由每项标准化特征与权重重新计算印度洋修正，并核对相邻季节的预报存档和计分记录。`method/`中的原方法用CMIP5模拟和SODA拟合系数，[GODAS](https://ftp.cpc.ncep.noaa.gov/godas/monthly/)为预报输入，[ERSSTv6](https://downloads.psl.noaa.gov/Datasets/noaa.ersst.v6/sst.mnmean.nc)为检验目标。从头拟合还需外部网格和`CMIP5_compact.npz`、`CMIP5_map.npy`等中间数组。

### 复算

在此目录用Python 3.10及以上版本运行`python3 -B check.py`，只需标准库和随附表格。重绘时安装NumPy和Matplotlib，再运行`python3 -B plot.py`。

[来源与基准](https://zenodo.org/records/8067393)
