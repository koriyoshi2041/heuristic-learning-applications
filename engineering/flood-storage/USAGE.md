# Sediment stored between flood peaks

![Sediment stored between flood peaks](figure.png)

Across seven held-out floods, exported mass MAE was 18.16 kg versus 19.22 kg for nearest-neighbor matching and 51.03 kg for R75.

Conserve the mobile sediment inventory during low flow. For instantaneous flux, ridge regression had the lower error. The evaluation records and research code are in river/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 两次洪峰之间的泥沙库存

七场留出水槽洪水中，整场输出质量平均绝对误差为18.16千克，近邻法为19.22千克，R75为51.03千克。

在低水期跟踪可动泥沙库存的收支。逐时输沙率上岭回归误差更小。 评测记录和研究代码在river/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://doi.org/10.1029/2023WR035406 · https://doi.org/10.1029/2024JF007772 · https://doi.org/10.6084/m9.figshare.22810439.v2 · https://esurf.copernicus.org/articles/14/115/2026/ · https://ndownloader.figshare.com/files/40551113 · https://www.bedloadweb.com/Les%20equations.pdf

## Figure · 图示

Each point integrates a full run. The twelve windows from the same flood form a single observation.

每个点汇总同一场洪水的十二个时段，以整场洪水为一个观测单位。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
