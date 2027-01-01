# Roles and planning in two-stage decisions

![Roles and planning in two-stage decisions](figure.png)

Across 8,088 held-out decisions NLL fell from 0.5232 to 0.4837. Centaur-70B scored 0.5082. A later hybrid scored 0.4745.

The hybrid added information from 21 spaceship participants after initial evaluation. A separate transfer check on 94 participants compared the earlier and revised rules on 28,025 decisions. Lower negative log likelihood (NLL) is better. Specialists learn from in-task development examples and score legal actions. Published Centaur losses use the full vocabulary.

**Figure 1.** Mean loss per choice is displayed separately by decision stage. The hybrid is a follow-up. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://github.com/marcelbinz/Llama-3.1-Centaur-70B/tree/f8038fb57e052614a1d0aae3e58bf5cca93da883/generalization)

## 两阶段决策中的角色与规划

8,088次留出决策上，负对数似然从0.5232降至0.4837，Centaur-70B为0.5082。后续混合模型达到0.4745。

初次评测后，混合模型增加了21名飞船任务参与者的信息。另在94人共28,025次选择上检验早期规则和改进规则的迁移效果。负对数似然越低越好。任务专用模型使用任务内开发样本，只给合法动作分配概率。公开Centaur损失按完整词表计算。

**图 1.** 分决策阶段展示平均损失，混合模型采用追加实验结果。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://github.com/marcelbinz/Llama-3.1-Centaur-70B/tree/f8038fb57e052614a1d0aae3e58bf5cca93da883/generalization)
