# Ranking aftershock locations

![Ranking aftershock locations](figure.png)

Mean map AUROC rose from 0.7865 to 0.8204 across 37 maps. Recall in the top tenth rose from 45.15% to 54.08%.

Combine fault-edge distance, depth and smoothed stress after development on 21 earlier maps. The comparator is a map-level tree model. Each map receives equal weight. Several maps can refer to the same event.

### Comparing the two evaluation sets

[DeVries et al., Nature 2018](https://www.nature.com/articles/s41586-018-0438-y) reported a pooled AUROC of 0.849. On the authors’ 57 test maps, the [released network](https://github.com/phoebemrdevries/Learning-aftershock-location-patterns) scored 0.84857 across 1,378,120 cells. Using the depth and position of each cell within its map raised this to 0.87198. These maps informed rule development and calibration. For each of the 15,472 positive cells we compared its score to every negative cell in the entire pool. The [map totals](tables/pooled-pairs.csv) count wins and ties, giving half credit for ties.

The additional 37 maps come from the original authors’ training list. We took one map per year and location prefix unused in the earlier rounds. Averaging AUROC equally across maps gave 0.82037 for the rule, 0.82017 for logistic regression on the same three features and 0.78648 for the previous tree. The rule beat the tree on 29 maps. We compare the original network only on its 57 test maps.

For an optional rerun of the pooled comparison, place the authors’ `Testing.h5`, `TheBestWeights.h5`, `Testing_FileNames.h5` and `Training_FileNames.h5` under `method/data/`. Place the grid CSVs for the 57 test maps and first 22 training maps under `method/data/maps/`. The script reads the file lists in their original order. With NumPy, SciPy, pandas, h5py and scikit-learn, run `python3 -B method/advance/pooled_pairs.py` to print the pair counts.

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

### 两批地图的对照

[DeVries等，Nature 2018](https://www.nature.com/articles/s41586-018-0438-y)报告合并AUROC为0.849。把作者57张测试图的1,378,120格合并，用[原网络权重](https://github.com/phoebemrdevries/Learning-aftershock-location-patterns)复算得到0.84857。加入每格的深度及其在整张地图中的相对位置后，达到0.87198。开发规则和校准时用过这批图。对15,472个阳性格，每格分别与全部地图的每个阴性格比高低。[逐图汇总](tables/pooled-pairs.csv)记录胜出与打平的次数，平局计半分。

追加的37张图取自原作者训练清单，按前几轮未见的年份与地点代码各取一张。逐图计算AUROC后等权平均，规则为0.82037，使用同样三项特征的逻辑回归为0.82017，原树为0.78648。规则在29张图上超过原树。原作者网络只在其57张测试图上比较。

完整重跑合并比较时，将作者的`Testing.h5`、`TheBestWeights.h5`、`Testing_FileNames.h5`和`Training_FileNames.h5`放入`method/data/`，将57张测试图及前22张训练图的格网CSV放入`method/data/maps/`。程序按文件清单原顺序读取。安装NumPy、SciPy、pandas、h5py和scikit-learn后，运行`python3 -B method/advance/pooled_pairs.py`打印逐图比较计数。

**图 1.** 每个点比较同一张地图的两个分数，蓝点表示几何规则得分更高。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://www.nature.com/articles/s41586-018-0438-y)
