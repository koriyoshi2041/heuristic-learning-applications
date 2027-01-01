# Recovering missing food-web links

![Recovering missing food-web links](figure.png)

On 29 Mangal webs, the first ten suggestions recovered 6.50 hidden links on average versus 6.07 for normalized L3 and 4.49 for fixed EdgePredict.

Hide 20% of recorded undirected links in each of 50 masks. Combine squared weighted Jaccard similarities at both ends. Average over masks within each web, then weight webs equally. GATEWAy results in ecology.csv are development data.

### Published link predictors on the same masks

Our rule recovered 6.505 links per ten suggestions. A local implementation of the [hierarchical random graph](https://www.nature.com/articles/nature06830) averaged 5.300 using four chains of 1,500 sampled trees. The [structural perturbation method](https://doi.org/10.1073/pnas.1424644112) averaged 5.837 over ten perturbations per mask. [L3](https://www.nature.com/articles/s41467-019-09177-y) averaged 5.457. Our rule scored higher on 28, 26 and 25 webs respectively. The normalized L3 variant above uses a different score. [Linear optimization](https://arxiv.org/abs/1804.00124) with α = 0.1 recovered 6.320.

For each study the [mask scores](tables/masks.csv) pair methods on seeds 660000 through 660049. Ties at rank ten receive expected credit under random ordering. The check reconstructs [the web averages](tables/mangal_29.csv) and counts paired wins. The method code implements the neighborhood vote. All published baselines were scored locally on this Mangal task.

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

### 在同一批隐藏连接上重测论文方法

我们的规则每十个候选平均找回6.505条连接。按[层次随机图](https://www.nature.com/articles/nature06830)重写的程序用四条链各抽取1,500棵树，平均找回5.300条。[结构扰动法](https://doi.org/10.1073/pnas.1424644112)每轮遮边做十次扰动，平均找回5.837条。[L3](https://www.nature.com/articles/s41467-019-09177-y)平均找回5.457条。规则分别在28、26、25张网上胜出。上文的归一化L3采用另一种计分。[线性优化](https://arxiv.org/abs/1804.00124)取α = 0.1时找回6.320条。

[逐次结果](tables/masks.csv)按每张网的种子660000至660049配对。第十名同分时，按随机排序的期望命中数计分。检查程序复算[各网平均值](tables/mangal_29.csv)和逐网胜场。方法代码实现邻域投票。上述论文方法的分数均来自本地Mangal评测。

**图 1.** 每点对应一张Mangal食物网，蓝点表示邻域规则胜出。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://networks.skewed.de/net/mangal)
