# Weak orbital signals and observing cadence

![Weak orbital signals and observing cadence](figure.png)

At 459 real observing times, local correction recovered 61.5% of 2,048 injected signals in the reference noise model, versus 39.2% for D12 and 67.1% for GP.

The strongest peak in the actual velocities moved from 3.236 to 7.456 days under different noise corrections. To measure recovery we used simulated signals, calibrating each threshold on a separate draw. Three noise settings are retained. For NumPy/SciPy/pandas simulation put the original supplementary table 142 at data/rv.txt and run holdout.py.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 观测时间和弱周期信号

沿用459个观测时刻，参考噪声模型下2,048次注入试验中，局部校正找回61.5%，D12为39.2%，高斯过程为67.1%。

真实观测的最高峰随噪声校正由3.236天变为7.456天。检出率来自模拟信号，每种方法用独立模拟校准阈值，附三种噪声设定。将原论文补充表142放在data/rv.txt后可用holdout.py重做模拟。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://doi.org/10.1038/nature11572 · https://arxiv.org/abs/1510.05598

## Figure · 图示

Each method is evaluated on 2,048 injections per noise model at the original observing times.

沿用真实观测时刻，每种噪声模型分别注入2,048次信号。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
