# Settling speed from particle silhouettes

![Settling speed from particle silhouettes](figure.png)

The exploratory shape correction lowered material-balanced log error from 0.368 to 0.351. Selecting the correction inside each training fold gave 0.371.

Hold out one polymer at a time. Compare scaling, a fixed silhouette correction and selection based only on training materials. The evaluation records and research code are in particle/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 从轮廓预测颗粒沉降速度

探索性形状修正使材料等权对数误差从0.368降至0.351。每折仅在训练材料内选择修正项，误差为0.371。

每次留出一种聚合物，比较常数定标、固定轮廓修正和训练内选择。 评测记录和研究代码在particle/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://zenodo.org/records/16021332

## Figure · 图示

Hold out one polymer at a time. Compare scaling, a fixed silhouette correction and selection based only on training materials.

每次留出一种聚合物，比较常数定标、固定轮廓修正和训练内选择。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
