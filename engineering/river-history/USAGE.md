# Four time scales of river memory

![Four time scales of river memory](figure.png)

Taking the median of four updates reduced mean absolute log error from 0.460 to 0.348 on 263 days at GS1 and from 0.346 to 0.286 on 221 days at GS2.

Update the measurements from 6, 12, 24 and 48 hours ago using current hydrology. Compare their median to the six-hour estimate and a weighted mix. The evaluation records and research code are in state/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 四种时间尺度的河床记忆

四个时段的估计取中位数，GS1的263天平均绝对对数误差从0.460降到0.348，GS2的221天从0.346降到0.286。

用当前水情更新6、12、24和48小时前的观测，把中位数与六小时估计和加权组合比较。 评测记录和研究代码在state/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://zenodo.org/records/23339060 · https://zenodo.org/records/6202732

## Figure · 图示

Update the measurements from 6, 12, 24 and 48 hours ago using current hydrology. Compare their median to the six-hour estimate and a weighted mix.

用当前水情更新6、12、24和48小时前的观测，把中位数与六小时估计和加权组合比较。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
