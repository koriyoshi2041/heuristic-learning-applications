# Tracking individual choices in the apple task

![Tracking individual choices in the apple task](figure.png)

On 385,173 shared decisions, NLL fell from 0.3979 for the earlier rule to 0.3773. The specialist recorded lower loss than Centaur-70B (0.4129) for 467 of 497 participants.

Compare the ensemble and the earlier behavioral rule on the same prefix. Analyze the subsequent 310,627 choices separately over the same population. Lower negative log likelihood (NLL) is better. Specialists learn from in-task development examples and score legal actions. Published Centaur losses use the full vocabulary.

**Figure 1.** Each point is a participant’s mean loss. Centaur uses full-vocabulary probabilities. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://github.com/marcelbinz/Llama-3.1-Centaur-70B/tree/f8038fb57e052614a1d0aae3e58bf5cca93da883/generalization)

## 跟踪摘苹果任务中的个体选择

385,173次共同评测的选择中，负对数似然从早期规则的0.3979降至0.3773。497人中有467人的损失低于Centaur-70B，后者整体为0.4129。

在同一段前缀上比较集成预测与早期行为规则，同一批人随后的310,627次选择单独计算。负对数似然越低越好。任务专用模型使用任务内开发样本，只给合法动作分配概率。公开Centaur损失按完整词表计算。

**图 1.** 每个点为一位参与者的平均损失，Centaur使用全词表概率。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://github.com/marcelbinz/Llama-3.1-Centaur-70B/tree/f8038fb57e052614a1d0aae3e58bf5cca93da883/generalization)
