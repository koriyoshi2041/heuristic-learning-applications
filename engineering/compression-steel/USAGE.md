# Compression steel after diagonal cracking

![Compression steel after diagonal cracking](figure.png)

On 18 additional beams MAPE fell from 23.42% to 12.07%. Niwa scored 16.88% and the arch model scored 13.39%.

Use the measured shear at diagonal cracking and account for the compression bars in the transformed section. Exclude specimens repeated from the earlier paper. The evaluation records and research code are in steel/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 斜裂后的受压钢筋

18根新增梁上MAPE由23.42%降至12.07%，Niwa为16.88%，拱模型为13.39%。

给定斜裂时的实测剪力，在换算截面中计入受压钢筋，剔除与早期论文重复的试件。 评测记录和研究代码在steel/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://www.jstage.jst.go.jp/article/jsceje/65/2/65_2_178/_article/-char/ja

## Figure · 图示

The dashed line marks exact agreement. The same observations appear in both panels.

两个面板使用相同测量值，虚线表示预测与实测相符。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
