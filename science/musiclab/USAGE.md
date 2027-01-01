# Predicting the next 500 downloads

![Predicting the next 500 downloads](figure.png)

Using early rank in place of download counts reduced mean total variation from 16.54% to 15.42%.

The first 100 downloads in a new market set the local ranking. Combine it with the independent audience and four development markets, then predict shares for 48 songs. Each of eight held-out markets counts equally. The experiment uses published download counts.


**Figure 1.** Paired distances compare forecasts on each market’s next 500 downloads. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

### Rebuild from source

Download events are available in the [Michigan archive](https://github.com/UM-CSS/CSSLabs-Experiments/tree/86dd11432be87f0674da169571d372d19814da32/external/CM/musiclab_data). The extractor fetches the count tables. Use NumPy.

```sh
cd method
python3 -B fetch.py
python3 -B market.py --test
python3 -B verify.py
python3 -B ablate.py
python3 -B transfer.py --fetch
```

[Source and benchmark](https://www.princeton.edu/~mjs3/salganik_dodds_watts06_full.pdf)

## 预测接下来的500次下载

用早期名次替代下载次数，平均总变差距离从16.54%降到15.42%。

用新市场前100次下载的名次，结合独立人群和四个开发市场的历史，预测48首歌后续的份额。八个留出市场等权，输入为公开的下载计数。


**图 1.** 每个市场分别比较接下来500次下载的预测误差。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

### 从原始输入重跑

[密歇根归档](https://github.com/UM-CSS/CSSLabs-Experiments/tree/86dd11432be87f0674da169571d372d19814da32/external/CM/musiclab_data)提供下载记录，提取程序自动读取计数表。需要NumPy。

```sh
cd method
python3 -B fetch.py
python3 -B market.py --test
python3 -B verify.py
python3 -B ablate.py
python3 -B transfer.py --fetch
```

[原始资料与基准](https://www.princeton.edu/~mjs3/salganik_dodds_watts06_full.pdf)
