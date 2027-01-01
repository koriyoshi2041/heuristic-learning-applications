# Crack position and failure mode

![Crack position and failure mode](figure.png)

In eight retrospective cases the position rule matched all eight failure modes and cut shear MAE from 105.63 to 23.63 kN relative to cracking load alone.

The final crack location was read after failure. Several geometric thresholds give the same split on these eight beams. The evaluation records and research code are in location/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 裂缝位置与破坏模式

八个事后分析样本中，位置规则与八个破坏模式均相符。相对仅用斜裂荷载，剪力平均绝对误差从105.63降至23.63 kN。

裂缝位置在试验结束后读取，多种几何阈值均能得到相同分组。 评测记录和研究代码在location/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://www.jstage.jst.go.jp/article/jsceje/65/2/65_2_178/_article/-char/ja

## Figure · 图示

The dashed line marks exact agreement. The same observations appear in both panels.

两个面板使用相同测量值，虚线表示预测与实测相符。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
