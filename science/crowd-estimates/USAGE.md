# When is an individual bias worth correcting?

![When is an individual bias worth correcting?](figure.png)

The mean absolute log error fell from 0.3070 for the top-five median to 0.2807 with selective bias correction.

Use even-numbered questions to rank respondents within each domain. Correct the best respondent only if the median absolute deviation of log errors is at most 0.10. Otherwise use the top-three median. Score 50 odd-numbered questions equally. For object weights alone, the arithmetic mean was stronger.


**Figure 1.** Mean absolute log error is averaged within each domain. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://github.com/stanford-policylab/wisdom-of-crowds/tree/7493738b56016d302d332efa672c6f5a0ccd0cef)

## 何时值得校正个人偏差

前五人中位数的平均绝对对数误差为0.3070，选择性校正后为0.2807。

用偶数题在各领域内排序。第一名的对数偏差绝对中位差不超过0.10才校正，否则取前三人中位数。50道奇数题等权。单看物重题时算术平均更准。


**图 1.** 在各题目领域内分别计算平均绝对对数误差。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://github.com/stanford-policylab/wisdom-of-crowds/tree/7493738b56016d302d332efa672c6f5a0ccd0cef)
