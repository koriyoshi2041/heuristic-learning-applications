# Whole-target CASP score comparison

![Whole-target CASP score comparison](figure.png)

Across nine targets the follow-up score was 0.7316 Cα-lDDT versus 0.7081 for the full baseline and 0.4450 for the single-sequence reference.

Each target carries equal weight. Three targets come from CASP14 and six from CASP16. On the six shared targets the AF3 server reference scored 0.8829 and the follow-up scored 0.8059. The first chart shows the follow-up and the final chart shows the earlier comparison.

**Figure 1.** The nine targets are weighted equally. The lower chart in this document preserves the earlier benchmark comparison. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. This release contains benchmark scores and the evaluation code.

[Source and benchmark](https://predictioncenter.org/casp16/)

## CASP整题得分比较

九道题上，后续方案的平均Cα-lDDT为0.7316，完整基线为0.7081，单序列对照为0.4450。

每道题等权，三题来自CASP14，六题来自CASP16。六道共有题上AF3服务器得分0.8829，后续方案为0.8059。首图为后续实验，文末图为早期比较。

**图 1.** 九题等权，文末保留早期基准对照图。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。本例收录基准分数和评测代码。

[原始资料与基准](https://predictioncenter.org/casp16/)

![Target-level scores / 分题成绩](scores.png)

## Single-sequence comparison · 单序列对照

In [scores.csv](tables/scores.csv), `one_m3` uses the [OFoldX port of AlphaFold2 model 3](https://huggingface.co/oteam/alphafold2-model-3/tree/890e83f7424049e20f320868b0bf16d6b399bd6e) with a single input sequence, no templates and three recycles. `max_budget` selects among ESMFold-family predictions by confidence with an extra run for low-confidence cases. On these nine historical development chains, mean whole-chain Cα-lDDT was 0.4450 for `one_m3` and 0.7316 for `max_budget`. The CASP competition entries had access to additional information.

[得分表](tables/scores.csv)的`one_m3`使用[OFoldX移植的AlphaFold2模型3](https://huggingface.co/oteam/alphafold2-model-3/tree/890e83f7424049e20f320868b0bf16d6b399bd6e)，输入一条序列，使用零模板和三次回收。`max_budget`根据置信度从ESMFold系列预测中选取结果，遇到低置信度样本时加算一次。在九条历史开发链上，两者的整链平均Cα-lDDT分别为0.4450和0.7316。CASP参赛系统使用了额外信息。
