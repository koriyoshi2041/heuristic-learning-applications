# Predicting metabolic rates for unseen taxa

![Predicting metabolic rates for unseen taxa](figure.png)

Across 801 species and six grouped partitions, the hybrid averaged 0.13957 RMSE, versus 0.14030 for the two-stage model plus trees and 0.14182 for the two-stage model.

Each repeat uses five folds on the same species. The genus-bootstrap interval for the gap to the tree mixture spans zero. On a separate 636-species test holding out orders and withholding temperature, the mixed model scored 0.13486 versus 0.17117 for the reference scaling law.

**Figure 1.** All six partitions use the same 801 species with genera kept intact. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://www.nature.com/articles/s41598-024-61595-1)

## 预测新分类群的代谢率

801个物种按属分组，六次重划的混合模型平均RMSE为0.13957，两阶段模型加树为0.14030，两阶段模型为0.14182。

六次均在同一批物种上做五折验证，按属重采样得到的混合模型与树组合之差的区间跨零。另在636种、按目留出且省去温度的实验中，混合模型为0.13486，标度律对照为0.17117。

**图 1.** 六次重划都使用相同的801个物种，同属样本分在一起。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://www.nature.com/articles/s41598-024-61595-1)
