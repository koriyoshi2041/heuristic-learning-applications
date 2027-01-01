# Ranking aftershock locations

![Ranking aftershock locations](figure.png)

Mean map AUROC rose from 0.7865 to 0.8204 across 37 maps. Recall in the top tenth rose from 45.15% to 54.08%.

Combine fault-edge distance, depth and smoothed stress after development on 21 earlier maps. The comparator is a map-level tree model. Each map receives equal weight. Several maps can refer to the same event.


**Figure 1.** Each point compares two models on the same map. Blue indicates that the geometry rule scores higher. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://www.nature.com/articles/s41586-018-0438-y)

## 余震空间排序

37张地图平均AUROC从0.7865升至0.8204，排名前10%区域的召回率从45.15%升至54.08%。

在早期21张地图上开发，结合断层边缘距离、深度和平滑应力，与树模型比较。地图等权，同一次地震可能对应多张地图。


**图 1.** 每个点比较同一张地图的两个分数，蓝点表示几何规则得分更高。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://www.nature.com/articles/s41586-018-0438-y)
