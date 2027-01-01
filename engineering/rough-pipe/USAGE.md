# Friction in sand-coated pipes

![Friction in sand-coated pipes](figure.png)

Over 362 observations MAPE was 1.359% for the shear rule, 1.424% for Cheng and 9.112% for Colebrook.

Fit the transition on five roughness ratios and evaluate it on the sixth. Pool the held-out points across all six ratios. The evaluation records and research code are in sand/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 砂粒粗糙管的摩阻

362次观测上，剪切公式MAPE为1.359%，Cheng为1.424%，Colebrook为9.112%。

用五种相对粗糙度拟合过渡关系，在第六种上验证，再合并所有留出测点。 评测记录和研究代码在sand/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://arxiv.org/abs/2004.12163 · https://doi.org/10.1103/PhysRevLett.124.084503 · https://ntrs.nasa.gov/citations/19930093938

## Figure · 图示

Dots are measurements. Lines trace predictions for the held-out roughness.

点为测量值，线为对应粗糙度留出时的预测。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
