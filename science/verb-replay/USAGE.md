# Reproducing published parameters for English verbs

![Reproducing published parameters for English verbs](figure.png)

Changing the integration width from 0.0001 to 0.001 increased agreement with the published parameter triples from 229 to 313 of 315 matched rows.

**Figure 1.** Each pair compares the proportion of matching parameter triples in the same table.

Each row represents one verb at one time resolution. Both population-size estimates must be within 1% of the table and the annual selection coefficient within 0.0005. We align the sign of the COHA coefficient with the published convention. The first five tables yielded 163 versus 226 matches in 226 rows. Two subsequent 40-year tables yielded 66 versus 87 in 89 matched rows. The published entry for *sit* in the 40-year book table has no matching input series.

The two remaining discrepancies were the final word *wet*. Appending a newline to the selected input made the original reader count its last observation twice and reproduced both printed values. Reading only successful records gave identical fits with and without the newline in all seven tests. This diagnostic isolates a possible input effect. The historical file endings are unknown.

The independent check uses the fitted numbers and reference values in the audit tables. To refit, place the seven text inputs and two source files from the [OSF archive](https://osf.io/qxgnj/) in `method/source/montero/` and the [article PDF](https://d-nb.info/1358480095/34) in `method/source/montero-article.pdf`. The included wrappers require a GNU C++17 compiler, pdftotext, pandas and NumPy. Run in `method/` after creating `data/`. The comparison covers fitted parameters, with significance simulation skipped.

```sh
mkdir -p data
python3 -B meshcheck.py
python3 -B mesh40_join.py
python3 -B endcheck.py
```

## Reproduce the comparison

Run `python3 -B check.py` in this directory with Python 3.10 or later. It uses the standard library and bundled tables. To regenerate the figure, install NumPy and Matplotlib and run `python3 -B plot.py`.

[Source and benchmark](https://doi.org/10.1515/cllt-2023-0064)

## 复算英语动词演化参数

积分宽度从0.0001改为0.001后，三项参数同时与刊表吻合的行数从229/315增至313/315。

**图 1.** 每行在同一张表中比较三项参数同时吻合的比例。

一行对应一个动词在一种时间粒度下的结果。两项规模参数的相对差均小于1%，年度选择强度的绝对差至多0.0005，才记为吻合。COHA的选择强度按刊表方向反号。先核的五张表共226行，吻合数从163升至226。之后两张40年表的89行中从66升至87。图书40年表的sit缺对应原始序列。

剩下的两处差异都在最后一个词wet。给用于检查的输入末尾加上换行，原读入程序会重复最后一次观察，此时两项数值都能复现。改为只在成功读入后处理记录，七份文件在两种末尾格式下的拟合都一致。历史文件的实际末尾格式仍待核对。

独立核验使用表中的实际拟合值和刊表值。重新拟合时，将[OSF归档](https://osf.io/qxgnj/)中七份文本和两份源码放入`method/source/montero/`，将[论文](https://d-nb.info/1358480095/34)放入`method/source/montero-article.pdf`。使用GNU C++17编译器、pdftotext、pandas和NumPy，在`method/`下执行上述三条Python命令，先建好`data/`目录。本次只比较拟合参数，跳过显著性模拟。

### 复算

在此目录用Python 3.10及以上版本运行`python3 -B check.py`，只需标准库和随附表格。重绘时安装NumPy和Matplotlib，再运行`python3 -B plot.py`。

[来源与基准](https://doi.org/10.1515/cllt-2023-0064)
