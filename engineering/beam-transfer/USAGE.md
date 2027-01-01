# Peak shear on an external series

![Peak shear on an external series](figure.png)

Across 20 new beams the depth-adjusted estimate scored 12.10% MAPE versus 15.58% for Niwa and 10.30% for Phoeuk.

Use geometry and material properties measured before loading. The separate trace file records numerical simulations with and without upper steel. The evaluation records and research code are in beam/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 外部试验中的梁峰值剪力

20根新梁上，高度修正式的MAPE为12.10%，Niwa为15.58%，Phoeuk为10.30%。

使用加载前已知的几何和材料参数。另附有无上部钢筋的数值模拟轨迹。 评测记录和研究代码在beam/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://engineering.purdue.edu/ · https://ibeton.epfl.ch/Publications/Theses/Cavagnis/These_EPFL_8216_Cavagnis.pdf · https://link.springer.com/article/10.1007/s40069-016-0168-1 · https://pmc.ncbi.nlm.nih.gov/articles/PMC12155873/ · https://www.jstage.jst.go.jp/article/jact/14/5/14_229/_pdf · https://www.jstage.jst.go.jp/article/jsceje/65/2/65_2_178/_pdf

## Figure · 图示

The dashed line marks exact agreement. The same observations appear in both panels.

两个面板使用相同测量值，虚线表示预测与实测相符。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
