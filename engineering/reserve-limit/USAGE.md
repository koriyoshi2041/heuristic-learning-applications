# Limit the estimated reserve after cracking

![Limit the estimated reserve after cracking](figure.png)

After excluding the short-span group, the capped estimate scored 13.85% MAPE against 16.84% for the Phoeuk floor.

This is an exploratory revision. On the original new cohort the uncapped path scored 28.14% against 17.51% for the comparison. The evaluation records and research code are in beams/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 限制裂后储备的估计值

除开短跨组，限制储备后的峰值误差为13.85%，以Phoeuk作下限为16.84%。

这是探索性修订。原始新增组上，未封顶路径误差为28.14%，对照为17.51%。 评测记录和研究代码在beams/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://constructii.incd.ro/Archive/2014-2/Constructii_2014_Vol.15_No.2_ID2014150202.pdf · https://data.mendeley.com/datasets/ghn9z27z6b/1 · https://doi.org/10.3151/jact.14.229 · https://doi.org/10.3151/jact.6.45 · https://engineering.purdue.edu/ · https://eprints.lib.hokudai.ac.jp/dspace/bitstream/2115/54265/1/easec13-B-6-4.pdf

## Figure · 图示

The dashed line marks exact agreement. The same observations appear in both panels.

两个面板使用相同测量值，虚线表示预测与实测相符。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
