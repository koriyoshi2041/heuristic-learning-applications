# Route habits in maze navigation

![Route habits in maze navigation](figure.png)

Across 2,168 decisions from nine test participants, NLL was 0.8755 with habits, 1.1060 without and 0.9396 for Centaur-70B.

Weight each participant by their number of decisions. The ablation removes learned habits and retains the route information. Lower negative log likelihood (NLL) is better. Specialists learn from in-task development examples and score legal actions. Published Centaur losses use the full vocabulary.

**Figure 1.** The route model with and without individual habits is evaluated for each participant. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

### Rebuild from source

Place the pinned Centaur generalization folder in `method/src/generalization/`. Use NumPy and the published per-item losses.

```sh
cd method
python3 -B scores.py
```

[Source and benchmark](https://github.com/marcelbinz/Llama-3.1-Centaur-70B/tree/f8038fb57e052614a1d0aae3e58bf5cca93da883/generalization)

## 迷宫中的行走习惯

九名测试参与者的2,168步中，考虑路线习惯时负对数似然为0.8755，移除该项后为1.1060，Centaur-70B为0.9396。

按决策步数加权。消融实验保留路线信息，移除习惯项。负对数似然越低越好。任务专用模型使用任务内开发样本，只给合法动作分配概率。公开Centaur损失按完整词表计算。

**图 1.** 按参与者比较保留和移除个人路线习惯后的得分。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

### 从原始输入重跑

将Centaur指定版本的generalization目录放入`method/src/generalization/`。使用NumPy及公开逐项损失。

```sh
cd method
python3 -B scores.py
```

[原始资料与基准](https://github.com/marcelbinz/Llama-3.1-Centaur-70B/tree/f8038fb57e052614a1d0aae3e58bf5cca93da883/generalization)
