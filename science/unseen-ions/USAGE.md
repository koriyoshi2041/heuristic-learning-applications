# Testing perovskite predictions on unseen ions

![Testing perovskite predictions on unseen ions](figure.png)

On 576 compounds across six partitions, balanced accuracy averaged 92.08% for the vote and 91.48% for the tolerance factor τ.

Both held-out cations are excluded from training in either role. Repeat the grouped test on the same table. The uncertainty interval spans zero. The earlier four-group results are retained for comparison.

**Figure 1.** Each row holds out both cations in either role. The six partitions reuse 576 compounds. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

[Source and benchmark](https://github.com/CJBartel/perovskite-stability/tree/965b8de5b379dde09a6cb1f223ae0f0b9d3ce54e)

## 新离子上的钙钛矿预测

576种化合物六次划分中，投票模型平均平衡准确率92.08%，容忍因子τ为91.48%。

训练集在两种位置都排除留出的两种阳离子。在同一张表上重复分组测试，差异的区间跨零。另附早期四组划分结果。

**图 1.** 每行在两个位置都留出两种阳离子，六次重划使用同一批576种化合物。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

[原始资料与基准](https://github.com/CJBartel/perovskite-stability/tree/965b8de5b379dde09a6cb1f223ae0f0b9d3ce54e)
