# Stream power and mobile bed fraction

![Stream power and mobile bed fraction](figure.png)

Mean absolute log error was 1.202 for the activity rule, 1.445 for R75 and 1.212 for GB4.

Average errors within sites first, then within geographic groups. Each group contributes equally. The evaluation records and research code are in Rivers/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 水流功率与河床活动比例

河床活动度公式的平均绝对对数误差为1.202，R75为1.445，GB4为1.212。

先在站内汇总误差，再对组内站点求平均，最后各组等权。 评测记录和研究代码在Rivers/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://esurf.copernicus.org/articles/11/681/2023/ · https://doi.org/10.5281/zenodo.7641313

## Figure · 图示

Each step adds a site. The headline estimate additionally balances groups.

每个台阶对应一个站点。正文指标另对组别等权。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
