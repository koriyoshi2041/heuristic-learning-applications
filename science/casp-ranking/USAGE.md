# CASP16 ranking penalties

![CASP16 ranking penalties](figure.png)

On 21 shared targets, mean penalty fell from 0.4230 for counts to 0.3517 for independent votes. Team 443 scored 0.2790.

Lower penalty is better. Compare identical target sets, excluding T1226 from the shared panel. The reported values follow the repository scoring convention. The alternative web convention in both.csv shows how ties affect scoring.

**Figure 1.** Points below the diagonal have a lower penalty for independent voting. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. This release contains benchmark scores and the evaluation code.

[Source and benchmark](https://predictioncenter.org/casp16/)

## CASP16排名罚分

21道共有题上，按票数计分的平均罚分为0.4230，独立投票为0.3517，443队为0.2790。

罚分越低越好。共同题集排除T1226。正文使用仓库评分约定。both.csv另列网页计分法，方便比较平局处理的影响。

**图 1.** 对角线下方表示独立投票的罚分更低。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。本例收录基准分数和评测代码。

[原始资料与基准](https://predictioncenter.org/casp16/)
