# When a missing operation can be restored

![When a missing operation can be restored](figure.png)

In one selected curriculum, a swap cut the score from 23/24 to 0/24. Restoring the missing operation before stage two recovered 23/24. A later transfer of its descendant also recovered 23/24.

**Figure 1.** The first five points are training-stage counts. The final point measures new tasks after four queries.

This diagnostic uses curriculum 12 from the swap experiment. Swapping sort and increment removed the increment-then-prepend-last operation. Restoring that entry before stage two recovered the original score. Reinstating it at later stages yielded zero.

Before stage three we also replaced one entry with a longer operation from the original second stage. This descendant adds another prepend-last step and then computes prefix sums. It restored 23 successes, as did its equivalent reordering. Replacing an entry with the original shorter operation, a reordered control or a shuffled library gave zero. The effect depends on which entry is displaced. Two of five direct replacements with the descendant succeeded.

## Task and scoring

The Cawl list learner starts with 14 primitive operations. At each of five stages it gets 24 tasks with 12 input–output examples each. It stores up to five pairs of operations found in at least two distinct solved behaviors. Search has a budget of 150,000 expanded primitive operations per index.

The final test uses 24 tasks per synthetic curriculum. The generator composes 65 primitive steps per target. The learner requests four answers from eight possible inputs and succeeds only if its final program matches all 24 hidden outputs. Tasks within one curriculum share a library.

## Reproduce

Run the following in this directory with Python 3.10 or later. The checks and full replay use only the standard library. `tables/records.json` contains synthetic seeds and observed results. The full replay regenerates tasks locally and checks them against those records.

```sh
python3 -B check.py
python3 -B reproduce.py --world 12
python3 -B reproduce.py --jobs 2
```

To regenerate the figure, install NumPy and Matplotlib and run `python3 -B plot.py`. The data source is the included generator. For background on the broader system, see [Cawl Inferior](https://github.com/koriyoshi2041/cawl-inferior).

## 何时补回丢失的操作

选出的这套课程中，一次互换使成绩从23/24降至0/24。第二代开始前补回缺失的操作可恢复到23/24。稍后移入其派生操作也能恢复到23/24。

**图 1.** 前五个点统计各代训练题解出数，最后一点为四次询问后的新题成绩。

本例取单次互换实验的第12号课程。将排序与逐项加一互换后，先加一再将末项复制到开头的操作消失。第二代开始前补回这个操作，成绩恢复。等到更晚才补回，得分保持为零。

第三代开始前，另用原第二代学到的较长操作替换一个条目。这个派生操作追加一次末项前置，再求前缀和。它和等价改写都能恢复23题。改放原短操作、顺序扰动的对照或只调整操作库顺序均得零分。替换掉哪一项也有影响，逐个位置直接替换时5个位置有2个成功。

### 任务和计分

Cawl列表学习器从14种基本操作出发，依次学习五代任务。每代24题，每题给12对输入输出。在至少两种不同解法行为中出现的相邻操作对里，最多选5对加入操作库。每次建立候选索引的预算为展开后150,000次基本操作。

每套合成课程有24道终测题。出题程序按65步基本操作构造每题。学习器从8个可选输入中询问4次，最终程序在另外24个隐藏输入上全部答对，才算解出该题。同一课程内的题目共享操作库。

### 复算

使用Python 3.10及以上版本，在本目录运行`python3 -B check.py`快速核对。运行`python3 -B reproduce.py --world 12`可重建指定课程，运行`python3 -B reproduce.py --jobs 2`重跑本例全部课程。两种复算均只用标准库。`tables/records.json`保存生成种子与实验记录。另安装NumPy和Matplotlib后，可用`python3 -B plot.py`重绘。数据由随附生成器构造，系统背景见[Cawl Inferior](https://github.com/koriyoshi2041/cawl-inferior)。
