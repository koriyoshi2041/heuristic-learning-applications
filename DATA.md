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

## Data credits and transformations

### Pulsar candidates

[Lyon, R. (2015). HTRU2. UCI Machine Learning Repository](https://doi.org/10.24432/C5DK6R) is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The pulsar candidate tables retain row identifiers and labels. We added splits, predictions and links between observations.

### Inventions

- **Linkages and writing machines.** [LInK](https://openreview.net/pdf?id=a1MRjOL6WJ) is the work of Amin Heyrani Nobari, Akash Srivastava, Dan Gutfreund, Kai Xu and Faez Ahmed (TMLR, 2024). `bars` and `writer` store the target curves and mechanism parameters needed for replay in `sources/reference.npz`. The numeric inputs come from `alphabet.npy`, `alpha_res.npy` and `alpha_z.npy` in the [LInK Alphabet Demo](https://huggingface.co/spaces/ahn1376/LInKAlphabetDemo/tree/3b2603c0410813c487012ac6f1cdf0d523d0aa1b). The [demo metadata](https://huggingface.co/spaces/ahn1376/LInKAlphabetDemo/blob/3b2603c0410813c487012ac6f1cdf0d523d0aa1b/README.md) specifies the [MIT License](https://opensource.org/license/mit). The separate [scoring code](https://github.com/ahnobari/LInK/blob/caff27e92fd3fda8e5176ea07af8e880d6e53304/Test.py) consulted for the comparison carries [CC BY-NC-SA 4.0](https://github.com/ahnobari/LInK/blob/caff27e92fd3fda8e5176ea07af8e880d6e53304/LICENSE).
- **Cutting and triangulations.** `cutting` converts fields and units from the [SawNest benchmarks](https://sawnest.com/benchmarks) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), adds door orders and generates new layouts. `flips` uses point sets and triangulations from [CG:SHOP 2026](https://cgshop.ibr.cs.tu-bs.de/competition/cg-shop-2026/) and compares the new schedules with the [ETH Flippers bounds](https://github.com/Lbattini/ETH-flippers-CGSHOP2026/blob/a8aba724174dc915c94fe531c2ea3ab5913301cb/instancesStats.json).
- **Solar coatings.** `solar` reconstructs the layer design in [Bennet et al., Fig. 8](https://arxiv.org/pdf/2309.09760#page=13) and uses the [archived optimization runs](https://doi.org/10.5281/zenodo.15073784) (Anonymous, 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) for comparison. It recalculates absorption for each design.

### Planetary environments

- **Reflectance.** [Kokaly et al., USGS Spectral Library v7](https://doi.org/10.5066/F7RR1WDJ) (2017, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)) contributed 1,033 spectra and the [ECOSTRESS Spectral Library v1.0](https://speclib.jpl.nasa.gov/) contributed 1,829. [The extraction script](worlds/spectra/data.py) integrates each interpolated spectrum over 20 nm bands centered every 10 nm from 450 to 1,000 nm. [The input manifest](worlds/spectra/sources.json) records the mirrors and checksums.
- **ECOSTRESS credit.** Data courtesy of the Jet Propulsion Laboratory, California Institute of Technology, Pasadena, California. Copyright © 2017, California Institute of Technology. All rights reserved. The library references are [Meerdink, Hook, Roberts and Abbott (2019)](https://doi.org/10.1016/j.rse.2019.05.015) and [Baldridge, Hook, Grove and Rivera (2009)](https://doi.org/10.1016/j.rse.2008.11.007).
- **Sinking particles.** `ocean` converts 51 complete records from [Karakas et al. (2009)](https://doi.org/10.1594/PANGAEA.755949) to sinking speeds in mm/s. [Ploug, Iversen and Fischer (2008)](https://doi.org/10.1594/PANGAEA.761120) supply the dense-particle comparison. Both PANGAEA datasets use [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- **Titan.** The Open University team provided the [Huygens Surface Science Package data through NASA PDS](https://pds.nasa.gov/ds-view/pds/viewProfile.jsp?dsid=HP-SSA-SSP-3%2F4-DESCENT-V1.0). `titan` converts ACC-E samples 69–159 at 2.054 N per count and analyzes samples 71–157 after filtering.

### Engineering

- **River workbook.** [Hosseiny, Masteller, Dale and Phillips (2023)](https://doi.org/10.5281/zenodo.7641313) released the supplemental workbook under [GPL-2.0-or-later](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html). The same terms apply to the 8,117 observations exported with shortened column names in [river.csv](engineering/four-samples/river/river.csv). To fetch the workbook, verify its digest and repeat the conversion, run `python3 -B data.py` in [four-samples/river](engineering/four-samples/river/) or [bedload-power/Rivers](engineering/bedload-power/Rivers/) with curl, NumPy, pandas and openpyxl.
- **Swiss streams.** `stream-memory` and `hydraulic-changes` aggregate the [Rickenmann et al. observations](https://doi.org/10.16904/envidat.459) by event and time window. The Erlenbach comparison in `four-samples` groups [Beer and Fritschi’s one-minute observations](https://doi.org/10.16904/envidat.171) into five-minute intervals. Both EnviDat records specify the WSL Data Policy.

The following engineering inputs use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- **Flume experiments.** `flood-storage/river` includes unchanged copies of `fig3.csv` and `fig10a.csv` from [Pierce, Hassan and Chartrand (2024)](https://doi.org/10.5281/zenodo.10910978). [ingest.py](engineering/flood-storage/river/ingest.py) also averages `fig4a.csv` over five-minute intervals. The transfer comparison pairs the feed schedules in [Hassan and Li (2023)](https://doi.org/10.6084/m9.figshare.22810439.v2) with a run without sediment supply.
- **Field observations.** `pinos` forms adjacent five-minute pairs from Luong et al. ([2024](https://doi.org/10.5281/zenodo.13357002), [2026](https://doi.org/10.5281/zenodo.18697740)). `river-history` aligns [Mancini et al. (2026)](https://doi.org/10.5281/zenodo.23339060) seismic bedload estimates with [Müller and Miesen (2022)](https://doi.org/10.5281/zenodo.6202732) discharge in UTC before aggregating over six hours.
- **Materials.** `particle-settling` computes shape measurements for four polymers from [Dittmar (2025), v3](https://doi.org/10.5281/zenodo.16021332). `crack-profile` aligns the crack profiles in [Krefft, Fröhlich, Hoegner and Dauberschmidt (2026)](https://doi.org/10.5281/zenodo.18770146). The beam comparisons in `reserve-limit` include records from [Ahmad and Cotsovos (2023)](https://data.mendeley.com/datasets/ghn9z27z6b/1).
- **Published plots.** `copper-oxide` and `copper-recovery` use digitized temperatures from [Lee et al. (2025)](https://doi.org/10.3390/fluids10110303). `vertical-seawall` estimates overtopping discharge from points in [Cecioni, Pepi and Franco (2025), Fig. 6](https://doi.org/10.1016/j.coastaleng.2024.104689).

## 数据署名与处理方式

### 脉冲星候选

[Lyon, R. (2015). HTRU2. UCI机器学习库](https://doi.org/10.24432/C5DK6R)按[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)提供数据。脉冲星候选表保留行号和标签，我们另加了分组、预测和观测间的对应关系。

### 发明创造

- **连杆与写字机。** [LInK](https://openreview.net/pdf?id=a1MRjOL6WJ)由Amin Heyrani Nobari、Akash Srivastava、Dan Gutfreund、Kai Xu和Faez Ahmed发表于TMLR（2024）。`bars`和`writer`的`sources/reference.npz`保存复算所需的目标曲线和机构参数。数值来自[LInK Alphabet Demo](https://huggingface.co/spaces/ahn1376/LInKAlphabetDemo/tree/3b2603c0410813c487012ac6f1cdf0d523d0aa1b)的`alphabet.npy`、`alpha_res.npy`和`alpha_z.npy`。[演示页面的元数据](https://huggingface.co/spaces/ahn1376/LInKAlphabetDemo/blob/3b2603c0410813c487012ac6f1cdf0d523d0aa1b/README.md)标明[MIT许可](https://opensource.org/license/mit)。对照时另行参考的[评分代码](https://github.com/ahnobari/LInK/blob/caff27e92fd3fda8e5176ea07af8e880d6e53304/Test.py)使用[CC BY-NC-SA 4.0](https://github.com/ahnobari/LInK/blob/caff27e92fd3fda8e5176ea07af8e880d6e53304/LICENSE)。
- **切板与三角剖分。** `cutting`按[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)使用[SawNest基准](https://sawnest.com/benchmarks)，转换字段和单位，增加带门板的订单并生成新排样。`flips`使用[CG:SHOP 2026](https://cgshop.ibr.cs.tu-bs.de/competition/cg-shop-2026/)的点集与三角剖分，将新翻转方案与[ETH Flippers给出的界](https://github.com/Lbattini/ETH-flippers-CGSHOP2026/blob/a8aba724174dc915c94fe531c2ea3ab5913301cb/instancesStats.json)比较。
- **太阳能薄膜。** `solar`重建[Bennet等人图8](https://arxiv.org/pdf/2309.09760#page=13)中的层厚设计，以[优化实验存档](https://doi.org/10.5281/zenodo.15073784)（匿名，2025，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）作对照，逐个方案重新计算吸收率。

### 行星环境

- **地表反射率。** [Kokaly等人的USGS光谱库第7版](https://doi.org/10.5066/F7RR1WDJ)（2017，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)）提供1,033条光谱，[ECOSTRESS光谱库1.0版](https://speclib.jpl.nasa.gov/)提供1,829条。[提取脚本](worlds/spectra/data.py)对光谱插值，按20纳米宽的波段积分取均值，中心波长从450到1,000纳米，每隔10纳米取一点。[输入清单](worlds/spectra/sources.json)记录镜像和校验和。
- **ECOSTRESS署名。** 数据由美国加利福尼亚州帕萨迪纳的加州理工学院喷气推进实验室提供。版权©2017年加州理工学院，保留所有权利。光谱库指定引用[Meerdink、Hook、Roberts和Abbott（2019）](https://doi.org/10.1016/j.rse.2019.05.015)及[Baldridge、Hook、Grove和Rivera（2009）](https://doi.org/10.1016/j.rse.2008.11.007)。
- **沉降颗粒。** `ocean`选取[Karakas等人（2009）](https://doi.org/10.1594/PANGAEA.755949)的51条完整记录，将沉速换算为毫米每秒。高密度颗粒对照来自[Ploug、Iversen和Fischer（2008）](https://doi.org/10.1594/PANGAEA.761120)。两份PANGAEA数据均使用[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)。
- **土卫六。** 英国开放大学团队通过[NASA PDS发布惠更斯号表面科学仪器数据](https://pds.nasa.gov/ds-view/pds/viewProfile.jsp?dsid=HP-SSA-SSP-3%2F4-DESCENT-V1.0)。`titan`按每计数2.054牛顿换算ACC-E第69至159号采样，滤波后分析第71至157号采样。

### 工程

- **河流工作簿。** [Hosseiny、Masteller、Dale和Phillips（2023）](https://doi.org/10.5281/zenodo.7641313)以[GPL-2.0-or-later](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html)发布补充工作簿。[river.csv](engineering/four-samples/river/river.csv)导出其中8,117条观测，简化列名，沿用相同许可。安装curl、NumPy、pandas和openpyxl后，在[four-samples/river](engineering/four-samples/river/)或[bedload-power/Rivers](engineering/bedload-power/Rivers/)运行`python3 -B data.py`，即可下载工作簿、校验并重做转换。
- **瑞士山溪。** `stream-memory`和`hydraulic-changes`按洪水事件和时段汇总[Rickenmann等人的观测](https://doi.org/10.16904/envidat.459)。`four-samples`中的Erlenbach对照将[Beer和Fritschi的逐分钟观测](https://doi.org/10.16904/envidat.171)聚合为五分钟时段。两份EnviDat记录均标明采用WSL数据政策。

以下工程输入使用[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。

- **水槽实验。** `flood-storage/river`原样保留[Pierce、Hassan和Chartrand（2024）](https://doi.org/10.5281/zenodo.10910978)的`fig3.csv`和`fig10a.csv`。[ingest.py](engineering/flood-storage/river/ingest.py)另将`fig4a.csv`按五分钟求均值。迁移实验把[Hassan和Li（2023）](https://doi.org/10.6084/m9.figshare.22810439.v2)的各个供沙方案与无供沙实验配对。
- **野外观测。** `pinos`从Luong等人的数据（[2024](https://doi.org/10.5281/zenodo.13357002)、[2026](https://doi.org/10.5281/zenodo.18697740)）构造相邻的五分钟时段对。`river-history`按UTC对齐[Mancini等人（2026）](https://doi.org/10.5281/zenodo.23339060)用地震信号估计的推移质输沙量和[Müller与Miesen（2022）](https://doi.org/10.5281/zenodo.6202732)的流量，再按六小时聚合。
- **材料。** `particle-settling`从[Dittmar（2025）第3版数据](https://doi.org/10.5281/zenodo.16021332)计算四种聚合物的颗粒形状指标。`crack-profile`对齐[Krefft、Fröhlich、Hoegner和Dauberschmidt（2026）](https://doi.org/10.5281/zenodo.18770146)的裂缝剖面。`reserve-limit`的梁试验对照使用[Ahmad和Cotsovos（2023）](https://data.mendeley.com/datasets/ghn9z27z6b/1)的记录。
- **论文读图。** `copper-oxide`和`copper-recovery`使用从[Lee等人（2025）](https://doi.org/10.3390/fluids10110303)图中读取的温度。`vertical-seawall`从[Cecioni、Pepi和Franco（2025）图6](https://doi.org/10.1016/j.coastaleng.2024.104689)的散点估算越浪流量。
