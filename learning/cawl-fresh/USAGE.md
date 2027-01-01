# Testing pooled rewrites on 48 new curricula

![Testing pooled rewrites on 48 new curricula](figure.png)

Pooling rewrites solved 741 of 1,152 new tasks versus 618 with the original syntax and 640 with a random equivalent rewrite.

**Figure 1.** The left panel shows total successes. The right panel pairs the two scores within each curriculum.

Use 48 new curriculum seeds, from 202701010000 through 202701010047. Each method sees the same examples, query pool and test inputs. At the first stage only, one method extracts fragments from the solver’s original program, two move value operations as early or as late as possible, and a fourth draws one equivalent ordering. The pooled method lets each solved behavior vote once for each fragment seen in any equivalent ordering.

The paired difference was 10.68 percentage points. Nine curricula improved, two declined and 37 tied. Pooling gained 150 previously missed tasks and lost 27 previously solved tasks. Scores are paired by curriculum to retain the dependence among tasks that share learned fragments.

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

## 在48套新课程上检验等价改写

在1,152道新题中，合并改写解出741题，沿用原写法解出618题，随机选择一种等价写法解出640题。

**图 1.** 左图为解出总题数，右图逐套课程显示配对差。

取连续48个新课程种子，从202701010000至202701010047。各方法面对相同的示例、可询问输入与隐藏题。只在第一代改动片段提取方式。对照组分别沿用原程序、尽量前移数值操作、尽量后移数值操作或随机抽取一种等价顺序。合并法遍历所有等价次序，每个已解程序行为对每种片段行为只投一票。

配对差为10.68个百分点。9套课程提高，2套下降，37套持平。合并法额外解出150题，原先解出的题中有27题失分。按课程配对可以保留同一操作库内题目之间的关联。

### 任务和计分

Cawl列表学习器从14种基本操作出发，依次学习五代任务。每代24题，每题给12对输入输出。在至少两种不同解法行为中出现的相邻操作对里，最多选5对加入操作库。每次建立候选索引的预算为展开后150,000次基本操作。

每套合成课程有24道终测题。出题程序按65步基本操作构造每题。学习器从8个可选输入中询问4次，最终程序在另外24个隐藏输入上全部答对，才算解出该题。同一课程内的题目共享操作库。

### 复算

使用Python 3.10及以上版本，在本目录运行`python3 -B check.py`快速核对。运行`python3 -B reproduce.py --world 0`可重建指定课程，运行`python3 -B reproduce.py --jobs 2`重跑本例全部课程。两种复算均只用标准库。`tables/records.json`保存生成种子与实验记录。另安装NumPy和Matplotlib后，可用`python3 -B plot.py`重绘。数据由随附生成器构造，系统背景见[Cawl Inferior](https://github.com/koriyoshi2041/cawl-inferior)。
