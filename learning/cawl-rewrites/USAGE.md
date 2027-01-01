# Learning from equivalent list programs

![Learning from equivalent list programs](figure.png)

Across 24 original curricula, pooling fragments from equivalent rewrites solved 363 of 576 tasks versus 303 from the original programs. All 303 original successes were retained.

**Figure 1.** The four curves sum exact successes after each query across the same tasks.

In stage one, adding one to each value commutes with sorting. The same holds for the other approved pairs of value and list operations. Moving value operations to the front solved 314 tasks and moving them to the back solved 303. The two orders solved different sets of tasks in five curricula.

The pooled method enumerates all reorderings reachable through these swaps. Each solved behavior gets one vote per distinct fragment behavior, even if that fragment occurs repeatedly. The library limit stays fixed. The gain came from four curricula. The other 20 tied. The independent follow-up uses 48 new curricula.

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

## 从等价的列表程序中学习

在原24套课程的576题上，合并等价改写中的片段后，解出题数从303升至363。原先解出的303题全部保留。

**图 1.** 四条曲线分别汇总相同题目上每次询问后的整题成功数。

第一代里，逐项加一与排序可以交换次序，其他指定的数值操作和列表操作也有相同性质。数值操作尽量前移解出314题，尽量后移解出303题。两种顺序在5套课程上解出的题目集合不同。

合并法枚举可由这些互换得到的全部等价写法。对每一种片段行为，同一种已解程序行为只投一票。操作库上限保持相同。增益来自4套课程，其余20套持平。后续另用48套新课程检验。

### 任务和计分

Cawl列表学习器从14种基本操作出发，依次学习五代任务。每代24题，每题给12对输入输出。在至少两种不同解法行为中出现的相邻操作对里，最多选5对加入操作库。每次建立候选索引的预算为展开后150,000次基本操作。

每套合成课程有24道终测题。出题程序按65步基本操作构造每题。学习器从8个可选输入中询问4次，最终程序在另外24个隐藏输入上全部答对，才算解出该题。同一课程内的题目共享操作库。

### 复算

使用Python 3.10及以上版本，在本目录运行`python3 -B check.py`快速核对。运行`python3 -B reproduce.py --world 0`可重建指定课程，运行`python3 -B reproduce.py --jobs 2`重跑本例全部课程。两种复算均只用标准库。`tables/records.json`保存生成种子与实验记录。另安装NumPy和Matplotlib后，可用`python3 -B plot.py`重绘。数据由随附生成器构造，系统背景见[Cawl Inferior](https://github.com/koriyoshi2041/cawl-inferior)。
