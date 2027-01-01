# Predicting human play in repeated games

![Predicting human play in repeated games](figure.png)

Across 3,100 decisions, NLL was 0.5327 for the conditional model, 0.5594 for a lookup table and 0.5521 for Centaur-70B.

Each test record contains 20 decisions. The released transcripts contain some payoff inconsistencies, so the comparison uses the recorded choices. Lower negative log likelihood (NLL) is better. Specialists learn from in-task development examples and score legal actions. Published Centaur losses use the full vocabulary.

**Figure 1.** Each point is one record. Centaur uses full-vocabulary probabilities. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://github.com/marcelbinz/Llama-3.1-Centaur-70B/tree/f8038fb57e052614a1d0aae3e58bf5cca93da883/generalization)

## 重复博弈中的人类选择

3,100次决策中，条件模型负对数似然0.5327，查表法0.5594，Centaur-70B为0.5521。

每条测试记录含20次决策。公开记录中部分收益标注有出入，评测目标采用实际记录的选择。负对数似然越低越好。任务专用模型使用任务内开发样本，只给合法动作分配概率。公开Centaur损失按完整词表计算。

**图 1.** 每个点代表一条记录，Centaur使用全词表概率。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://github.com/marcelbinz/Llama-3.1-Centaur-70B/tree/f8038fb57e052614a1d0aae3e58bf5cca93da883/generalization)
