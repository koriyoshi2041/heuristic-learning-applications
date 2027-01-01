# Update sediment transport with changes in flow

![Update sediment transport with changes in flow](figure.png)

Against ARX, the change rule lowered mean absolute log error from 0.637 to 0.574, 0.739 to 0.712 and 0.863 to 0.856 across the three sites.

Carry the previous measurement forward after adjusting it for the current flow. The within-flood test and matched-lag controls are separate evaluations. The evaluation records and research code are in swiss/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 用水力变化更新输沙量

三个站点上，水力增量法将ARX的平均绝对对数误差从0.637、0.739、0.863分别降到0.574、0.712、0.856。

依据本期水力变化修正上一次测量。洪水内逐时测试与同日期不同滞后测试分别复核。 评测记录和研究代码在swiss/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://www.envidat.ch/metadata/sediment-transport-observations-in-swiss-mountain-streams

## Figure · 图示

The three held-out sets contain 100, 235 and 859 observations.

三个留出集分别包含100、235和859次观测。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
