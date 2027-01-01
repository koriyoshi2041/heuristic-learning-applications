# Recovering missing food-web links

![Recovering missing food-web links](figure.png)

On 29 Mangal webs, the first ten suggestions recovered 6.50 hidden links on average versus 6.07 for normalized L3 and 4.49 for fixed EdgePredict.

Hide 20% of recorded undirected links in each of 50 masks. Combine squared weighted Jaccard similarities at both ends. Average over masks within each web, then weight webs equally. GATEWAy results in ecology.csv are development data.


**Figure 1.** Each point is one Mangal food web. Blue points favor the neighborhood rule. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://networks.skewed.de/net/mangal)

## 恢复食物网中隐藏的连接

29张Mangal食物网中，前十个候选平均找回6.50条隐藏连接，归一化L3为6.07，固定版EdgePredict为4.49。

每张图随机隐藏20%的已记录无向边，共做50次。合并两端邻域加权Jaccard相似度的平方。先在每张图内平均，再对各图等权平均。ecology.csv为开发阶段的GATEWAy结果。


**图 1.** 每点对应一张Mangal食物网，蓝点表示邻域规则胜出。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://networks.skewed.de/net/mangal)
