# Predicting a mouse’s next choice after a miss

![Predicting a mouse’s next choice after a miss](figure.png)

Across 9,920 choices by five held-out mice, accuracy rose from 70.37% to 71.55%.

The predictor keeps separate left and right biases and updates them after observing the next action. Compare the same rule with those updates disabled. Sessions restart from an empty history. The Brier score averages squared probability errors.

### Applying the same correction to two behavioral models

We rebuilt the ten-step logistic model (equation 2) and reinforcement learning model (equations 5–7) from [Hattori et al., Cell 2019](https://doi.org/10.1016/j.cell.2019.04.027). We trained on ten mice and scored 31 sessions from five others. We predict staying on the same side after an unrewarded choice, using at least ten previous valid choices.

| Model | Fixed accuracy | Online accuracy | Fixed Brier | Online Brier |
| --- | ---: | ---: | ---: | ---: |
| Logistic regression | 70.27% | 71.41% | 0.1951 | 0.1886 |
| Reinforcement learning | 69.89% | 71.25% | 0.1995 | 0.1902 |
| Recency rule | 70.37% | 71.55% | 0.1940 | 0.1878 |

Applying the same update to all three predictors left a 14-choice advantage over corrected logistic regression (7,098 versus 7,084 correct). The check replays the update from [side and reset flags](tables/updates.csv) and checks [trial predictions](tables/predictions.csv). The scores describe this post-miss subset.

**Figure 1.** Each row compares fixed and online predictors on the same mouse. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

### Rebuild from source

Place [the behavior archive](https://doi.org/10.5061/dryad.jq2bvq8fp) in `method/`. Use NumPy 2, SciPy and pandas. The extractor checks the table digest before loading.

```sh
cd method
python3 -B extract.py hattori_datasets_behavior.zip
python3 -B rl.py
python3 -B evaluate.py
```

[Source and benchmark](https://doi.org/10.1016/j.cell.2019.04.027)

## 小鼠落空后会换边吗

五只留出小鼠的9,920次选择中，准确率从70.37%提高到71.55%。

预测器分开记录左右两边的预测偏差，在看到下一次选择后更新，每场清零。与关闭更新的同一规则比较，同时计算预测概率与结果之间的均方误差。

### 给两种行为模型加上同样的校正

根据[Hattori等，Cell 2019](https://doi.org/10.1016/j.cell.2019.04.027)公式2重建十步逻辑回归，按公式5至7重建强化学习模型。用10只小鼠开发，另5只小鼠的31场记录用于评测。在已有至少十次有效选择后，预测这次落空后下次是否留在同侧。

| 模型 | 固定版准确率 | 在线准确率 | 固定版Brier | 在线Brier |
| --- | ---: | ---: | ---: | ---: |
| 逻辑回归 | 70.27% | 71.41% | 0.1951 | 0.1886 |
| 强化学习 | 69.89% | 71.25% | 0.1995 | 0.1902 |
| 近期选择加权规则 | 70.37% | 71.55% | 0.1940 | 0.1878 |

给三种模型加上同样的按侧校正后，我们的规则比校正过的逻辑回归多答对14次（7,098次对7,084次）。检查程序按[左右侧与每场重置记录](tables/updates.csv)重放更新，并核对[逐次预测](tables/predictions.csv)。分数针对上次未获奖励后的选择。

**图 1.** 每行比较同一只小鼠上的固定规则和在线更新。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

### 从原始输入重跑

从[行为数据归档](https://doi.org/10.5061/dryad.jq2bvq8fp)下载压缩包放进`method/`，使用NumPy 2、SciPy和pandas。读取前先检查表的摘要值。

```sh
cd method
python3 -B extract.py hattori_datasets_behavior.zip
python3 -B rl.py
python3 -B evaluate.py
```

[原始资料与基准](https://doi.org/10.1016/j.cell.2019.04.027)
