[English](README.md) · [简体中文](README.zh-CN.md)　 /　 [Sources · 来源](SOURCES.md)

# What is in a case?

Open a case through the [index](EXPERIMENTS.md). Its `USAGE.md` gives the question, inputs, comparison and instructions. The figure at the top is the case’s own `figure.png`. Follow its link to open the full image. A Git commit identifies the files used for that case.

## From saved records to a result

Run `python3 -B verify.py --list` for all paths. To inspect a single calculation, change to its folder and run `python3 -B check.py`. The offline scripts use the Python standard library. Some propagate a state or evaluate a formula directly. Others calculate metrics from observation-level predictions, decisions or saved simulation outputs.

For example, [the wind check](science/wind-cycles/check.py) takes a square root **after** averaging squared errors over forecast starts. [The river check](engineering/flood-storage/check.py) first integrates the flux in twelve intervals to get a single flood mass. [The graph task](learning/stop-supervision/USAGE.md) reports both route completion and the stricter score that also requires the requested starting person.

The results include development comparisons, held-out tests, reconstructions from published plots, and controlled simulations. Some experiments share observations or simulator code. Treat the case count as a navigation aid. Follow the evaluation unit in each case when comparing scores.

## Rebuild a figure or experiment

Use a working copy for full reruns. Scripts may regenerate their tables in place. Where supplied, `plot.py` or `figure.py` renders the case figure. NumPy and Matplotlib cover most plotting scripts. Other implementations use packages or compilers listed in the case notes or imported by the research modules. Selected mechanisms and cellular automata also have local HTML demonstrations.

Raw archives, upstream model weights and third-party software may need separate retrieval. [Sources](SOURCES.md) identifies the original work. Its authors’ data and software terms apply. The [EPRI SSRC](https://github.com/epri-dev/PV-Subhourly-Clipping) solar records use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The experiments extract time windows and compute temperature differences and errors.

For the optional HTRU2 author-model replay, put the [upstream](https://github.com/irfnt/Adaboost-DSNN/tree/bc7a986239e6210573b1a8609051eb0ba5bd55d8) files `adsnn.py` and `SNNadaboost.py` in `science/pulsar-eight/model/eight/source/`. Copy [the adapter](support/htru2/bridge.py) into `science/pulsar-eight/model/eight/` and place the UCI archive at `science/pulsar-eight/htru.zip`. The adapter checks both upstream file identifiers before loading their definitions. This optional run uses TensorFlow with legacy Keras support, imbalanced-learn, pandas and scikit-learn. In the case directory run `python3 model/eight/rotation.py keras`. The bundled decisions suffice for the offline comparison.

## Files and integrity

`SHA256SUMS` covers tracked files except the checksum list itself. From an unmodified checkout, `python3 -B verify.py` verifies that list, checks for one distinct figure per case, and runs each offline calculation from its own directory. Pass `--jobs 1` to run sequentially.

# 一项实验里有什么

从[实验目录](EXPERIMENTS.zh-CN.md)打开实验，`USAGE.md`说明问题、输入、对照和运行方法。页首展示该实验自己的`figure.png`，点击可看原图。每项实验对应一次Git提交。

## 从记录复算结果

用`python3 -B verify.py --list`查看全部路径。要检查一项计算，进入对应目录，运行`python3 -B check.py`。离线复算只用Python标准库。部分检查直接推演状态或代入公式，其他检查从逐条预测、决策或保存的模拟结果重算指标。

例如，[风场](science/wind-cycles/check.py)先跨起报时刻平均平方误差，再开平方。[河床库存](engineering/flood-storage/check.py)先对十二段流量积分，得到整场洪水输出的泥沙质量。[图上查找](learning/stop-supervision/USAGE.md)分别统计走完路线的次数，以及同时选对起点并走完路线的次数。

实验覆盖开发阶段比较、留出测试、论文读图和受控模拟。部分案例共用观测数据或仿真程序。案例数用于浏览目录，各项结果按其实际评测单位解读。

## 重绘与完整重跑

完整重跑时建议使用工作副本，部分程序会重新生成同名表格。附带`plot.py`或`figure.py`的实验可以直接用这些脚本重绘。大部分绘图使用NumPy和Matplotlib，其余依赖和编译器见各案例说明及研究代码中的导入项。部分机械装置和元胞自动机提供可在本地打开的HTML演示。

部分原始档案、上游模型权重和第三方程序需单独取得。[来源表](SOURCES.md)列出原始工作。第三方数据和软件沿用原作者的使用条款。[EPRI SSRC](https://github.com/epri-dev/PV-Subhourly-Clipping)光伏数据按[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)提供。这里选取时段并计算温差和误差。

完整重跑HTRU2原作者模型时，将[上游](https://github.com/irfnt/Adaboost-DSNN/tree/bc7a986239e6210573b1a8609051eb0ba5bd55d8)的`adsnn.py`与`SNNadaboost.py`放进`science/pulsar-eight/model/eight/source/`，把[适配脚本](support/htru2/bridge.py)复制到`science/pulsar-eight/model/eight/`，将UCI压缩包放到`science/pulsar-eight/htru.zip`。适配脚本在加载定义前核对两份源文件的标识。使用支持旧版Keras的TensorFlow、imbalanced-learn、pandas和scikit-learn，进入案例目录运行`python3 model/eight/rotation.py keras`。离线对照使用随附逐条决策即可。

## 文件校验

`SHA256SUMS`涵盖校验清单本身以外的所有跟踪文件。在原始检出目录执行`python3 -B verify.py`，会依次核对校验和、检查每项主图的唯一性、进入各目录运行离线复算。需要串行执行时加`--jobs 1`。
