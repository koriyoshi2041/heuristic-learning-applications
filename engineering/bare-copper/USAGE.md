# High-flux temperature on bare copper

![High-flux temperature on bare copper](figure.png)

On 16 additional measurements, team-balanced MAE was 0.160 K for the activation rule, 0.190 K for Rohsenow and 0.212 K for the earlier correction.

Each lab contributes equally. Within a lab, average each curve before pooling the curves. The evaluation records and research code are in boiling/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 光滑裸铜高热流下的温度

16个新增测点上，各团队等权的平均绝对误差为门槛公式0.160 K、Rohsenow 0.190 K、早期修正式0.212 K。

各实验室等权，同一实验室内先按曲线分别求误差再平均。 评测记录和研究代码在boiling/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://doi.org/10.3390/en14113062 · https://doi.org/10.3390/en19153460 · https://doi.org/10.3390/en15093108

## Figure · 图示

Values above zero indicate overestimation.

零线上方表示高估。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
