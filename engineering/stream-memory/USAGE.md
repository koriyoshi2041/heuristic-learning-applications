# Sediment memory in two Alpine streams

![Sediment memory in two Alpine streams](figure.png)

Using recent transport reduced mean absolute log error from 1.257 to 0.579 at Albula and from 0.968 to 0.769 at Erlenbach. ARX reached 0.637 and 0.739.

Within pairs matched on the static prediction, the interval with higher preceding activity carried more sediment in 22/24 and 64/73 comparisons. The evaluation records and research code are in Erlenbach/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 两条山溪的输沙记忆

利用近期输沙量后，Albula的平均绝对对数误差从1.257降至0.579，Erlenbach从0.968降至0.769。ARX分别为0.637和0.739。

匹配静态估计接近的时段后，前期活跃度较高的一侧在22/24及64/73对中输沙更多。 评测记录和研究代码在Erlenbach/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://www.envidat.ch/metadata/sediment-transport-observations-in-swiss-mountain-streams

## Figure · 图示

Each point compares two periods at one site. The line marks equal measured mass.

每个点为同一地点的两个时段，虚线表示实测输沙质量相同。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
