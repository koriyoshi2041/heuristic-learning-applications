# When equivalent programs teach different lessons

![When equivalent programs teach different lessons](figure.png)

Of 333 individual swaps, 25 changed final test outcomes across eight of 24 curricula. Scores could rise by 21 or fall by 23 tasks out of 24.

**Figure 1.** Each mark is one swap that changed an outcome. The other 308 swaps left all outcomes unchanged.

Starting from the original first-stage solutions, swap a single adjacent pair that commutes. For example, sorting a list and increasing every element by one give the same output in either order. The library learner can now see different neighboring fragments. Every swap starts from the same original curriculum, so the 333 trials are paired interventions, with shared material across trials.

The audit checks each exchanged pair on all lists of length zero through five over a four-value alphabet. It then verifies every stored swap and compares the last-stage test outcomes. The full replay regenerates all training and test lists.

## Task and scoring

The Cawl list learner starts with 14 primitive operations. At each of five stages it gets 24 tasks with 12 input–output examples each. It stores up to five pairs of operations found in at least two distinct solved behaviors. Search has a budget of 150,000 expanded primitive operations per index.

The final test uses 24 tasks per synthetic curriculum. The generator composes 65 primitive steps per target. The learner requests four answers from eight possible inputs and succeeds only if its final program matches all 24 hidden outputs. Tasks within one curriculum share a library.

## Reproduce

Run the following in this directory with Python 3.10 or later. The checks and full replay use only the standard library. `tables/records.json` contains synthetic seeds and observed results. The full replay regenerates tasks locally and checks them against those records.

```sh
python3 -B check.py
python3 -B reproduce.py --world 0
python3 -B reproduce.py --jobs 2
```

To regenerate the figure, install NumPy and Matplotlib and run `python3 -B plot.py`. The data source is the included generator. For background on the broader system, see [Cawl Inferior](https://github.com/koriyoshi2041/cawl-inferior).

## 等价程序如何改变下一代学到的操作

333次单独互换中，25次改变了最终作答结果，涉及24套课程中的8套。每套24题，最多增答对21题，也可少答对23题。

**图 1.** 每点为一次影响测试结果的互换，另外308次互换中各题结果都保持原样。

每次从原始第一代解法出发，只交换一对次序可互换的相邻操作。例如，排序和逐项加一的先后顺序不影响输出，却改变了学习器能观察到的相邻片段。333次干预分别从对应课程的原始版本开始，课程内各次实验共享材料。

核验脚本用四种数值构成长0至5的全部列表，逐对检查可交换性，核对记录中的每次互换和最终成绩。完整复跑会重建全部训练列表和测试列表。

### 任务和计分

Cawl列表学习器从14种基本操作出发，依次学习五代任务。每代24题，每题给12对输入输出。在至少两种不同解法行为中出现的相邻操作对里，最多选5对加入操作库。每次建立候选索引的预算为展开后150,000次基本操作。

每套合成课程有24道终测题。出题程序按65步基本操作构造每题。学习器从8个可选输入中询问4次，最终程序在另外24个隐藏输入上全部答对，才算解出该题。同一课程内的题目共享操作库。

### 复算

使用Python 3.10及以上版本，在本目录运行`python3 -B check.py`快速核对。运行`python3 -B reproduce.py --world 0`可重建指定课程，运行`python3 -B reproduce.py --jobs 2`重跑本例全部课程。两种复算均只用标准库。`tables/records.json`保存生成种子与实验记录。另安装NumPy和Matplotlib后，可用`python3 -B plot.py`重绘。数据由随附生成器构造，系统背景见[Cawl Inferior](https://github.com/koriyoshi2041/cawl-inferior)。
