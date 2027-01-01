# One measurement on a new pipe

![One measurement on a new pipe](figure.png)

With one reading, MAPE on the remaining 25 honed and 16 commercial pipe measurements was 0.51% and 0.75%.

Use the reported equivalent roughness, then pick the Reynolds number with the largest log gap between Cheng and Colebrook. An equal blend reached 0.66% on the commercial pipe. The evaluation records and research code are in sand/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 新管壁只测一次压降

取一次读数定标后，珩磨管余下25点和工业钢管余下16点的MAPE分别为0.51%和0.75%。

采用文献等效粗糙度，选取Cheng和Colebrook两式对数差最大的位置定标。等权组合在工业钢管上达到0.66%。 评测记录和研究代码在sand/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://arxiv.org/abs/2004.12163 · https://doi.org/10.1103/PhysRevLett.124.084503

## Figure · 图示

The circled point is the sole calibration measurement. All other observations enter the score.

圈内为唯一的定标点，其他点全部用于计分。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
