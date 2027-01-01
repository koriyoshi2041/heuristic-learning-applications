# Four CORE cognition studies

![Four CORE cognition studies](figure.png)

Specialist NLL on apples was 0.3540 versus CORE’s 0.3599 across 91,000 decisions. Games scored 0.5204, maze navigation 0.8613 and the follow-up two-stage model 0.4449.

Use study-specific test splits and legal keys. CORE distributes probability across 26 keys. The apple test contains 65 people, games 19 and the maze one. The initial two-stage model scored 0.4501 versus 0.4491 on 2,681 choices from nine people. The later mixture reuses that test. See the [paper](https://arxiv.org/abs/2610.13603).

**Figure 1.** The two-stage fit was revised on the same test. CORE scores 26 keys and the specialist scores legal actions. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://core-cognition.github.io/core-model/results)

## CORE认知基准的四项任务

91,000次摘苹果决策上，专用模型负对数似然0.3540，CORE为0.3599。博弈为0.5204，迷宫为0.8613，后续两阶段模型为0.4449。

沿用各研究的测试划分。专用模型按合法动作计分，CORE在26键上分配概率。摘苹果、博弈和迷宫分别测试65人、19人和1人。两阶段任务在9人的2,681次选择上，初版0.4501，CORE为0.4491。后续混合模型沿用同一测试集。[论文](https://arxiv.org/abs/2610.13603)。

**图 1.** 第二阶段模型调整后沿用同一测试集。CORE在26键上计分，专用模型只对合法动作计分。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://core-cognition.github.io/core-model/results)
