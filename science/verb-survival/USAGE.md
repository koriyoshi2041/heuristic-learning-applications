# Which English verbs stay irregular?

![Which English verbs stay irregular?](figure.png)

With rhyme groups held out, mean log loss dropped from 0.4923 for the frequency rule to 0.4499 for a memory model.

The target is whether a historically irregular verb remains irregular. Compare probabilities by averaging the negative log probability of the observed outcome. The companion table reports the other split and ablation results.

**Figure 1.** The cumulative distribution shows the proportion of held-out verbs below each log-loss threshold. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://www.nature.com/articles/nature06137)

## 哪些英语动词会保留不规则变化

按韵部分组留出时，平均对数损失从词频规则的0.4923降至记忆模型的0.4499。

目标是历史上的不规则动词是否仍保留不规则形式。用真实结果对应概率的负对数均值评测。另表列出其他划分和消融结果。

**图 1.** 累积分布显示留出动词中损失低于给定阈值的比例。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://www.nature.com/articles/nature06137)
