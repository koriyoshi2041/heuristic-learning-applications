[English](README.md) · [简体中文](README.zh-CN.md)　 /　 [Experiments](EXPERIMENTS.md) · [实验目录](EXPERIMENTS.zh-CN.md)

# Sources · 实验来源

The links below identify the data, methods or models behind each case. The case notes describe the local transformations and comparisons. For synthetic tests the source is the generator.

下表列出各实验的数据、方法或模型来源。具体处理与对照见各项实验说明，合成测试按生成程序追溯。

## Invention and design · 发明创造

| Case · 实验 | Sources · 来源 |
| --- | --- |
| [A two-cam pen plotter · 让两片凸轮记住笔迹](inventions/writer/USAGE.md) | [huggingface.co](https://huggingface.co/spaces/ahn1376/LInKAlphabetDemo/tree/main) |
| [A mechanically corrected lunar phase dial · 齿轮与五片凸轮构成的月相仪](inventions/moon/USAGE.md) | [eclipse.gsfc.nasa.gov](https://eclipse.gsfc.nasa.gov/phase/phases2001.html) |
| [A spring cam for the Difference Engine · 差分机主轴的弹簧补偿凸轮](inventions/babbage/USAGE.md) | [www.sciencemuseum.org.uk](https://www.sciencemuseum.org.uk/sites/default/files/2023-09/DE2_Technical_Description.pdf) |
| [A conditional carry pass for Difference Engine No. 2 · 巴贝奇差分机何时需要第二圈进位](inventions/carry/USAGE.md) | [www.sciencemuseum.org.uk](https://www.sciencemuseum.org.uk/sites/default/files/2023-09/DE2_Technical_Description.pdf) |
| [A straight-line Hoeken linkage · 用四根杆画直线](inventions/linkage/USAGE.md) | [www.robotpark.com](https://www.robotpark.com/academy/LR/51011_Hoekens_Linkage.pdf) |
| [Refitting the LInK alphabet · 重配26副纯连杆写字机构](inventions/bars/USAGE.md) | [huggingface.co](https://huggingface.co/spaces/ahn1376/LInKAlphabetDemo/tree/main) |
| [A variable-speed drive for a Jansen leg · 给海滩兽的腿加上变速器](inventions/walker/USAGE.md) | [planex2d.org](https://planex2d.org/docs/examples/jansen-linkage.html) |
| [Equal-mass bridges under moving loads · 等重桥梁的移动载荷试验](inventions/bridge/USAGE.md) | [www.topopt.mek.dtu.dk](https://www.topopt.mek.dtu.dk/apps-and-software/stochastic-gradient-matlab) |
| [Keeping a usable panel after cutting · 切完橱柜还能留出一扇门](inventions/cutting/USAGE.md) | [sawnest.com](https://sawnest.com/benchmarks) |
| [A fixed-focus cemented doublet · 固定探测面的双胶合透镜](inventions/optics/USAGE.md) | [www.thorlabs.com](https://www.thorlabs.com/catalogpages/obsolete/2020/ESK50-A.pdf) |
| [Solar coatings for direct and oblique light · 兼顾正射和斜射的太阳能减反膜](inventions/solar/USAGE.md) | [arxiv.org](https://arxiv.org/pdf/2309.09760#page=13) |
| [Asymmetric three-bit antenna weights · 非对称三位天线阵列](inventions/array/USAGE.md) | [doi.org](https://doi.org/10.1109/JRPROC.1946.225956) |
| [A one-step change to a 16-element antenna array · 只调一档的16阵元天线设计](inventions/array-window/USAGE.md) | [zhangxuejing7.github.io](https://zhangxuejing7.github.io/HomePage/data/DSParrayGeo.pdf) |
| [Fewer edge flips at the same optimal round count · 保持最优轮数，少翻几条边](inventions/flips/USAGE.md) | [cgshop.ibr.cs.tu-bs.de](https://cgshop.ibr.cs.tu-bs.de/competition/cg-shop-2026/) |
| [Ten operations for 2ˣ · 十步四则运算估算2ˣ](inventions/numeric/USAGE.md) | [proceedings.mlr.press](https://proceedings.mlr.press/v306/real26a.html) |

## Artificial life · 人工生命

| Case · 实验 | Sources · 来源 |
| --- | --- |
| [Timing a local edit in Langton loops · 什么时候只改变兰顿环的子代](life/loop-timing/USAGE.md) | [doi.org](https://doi.org/10.1016/0167-2789%2884%2990256-2) |
| [Inherited spacing in Langton loops · 兰顿环里的可遗传间距](life/loop-inheritance/USAGE.md) | [doi.org](https://doi.org/10.1016/0167-2789%2884%2990256-2) |
| [Inheritance and the update rule for unlisted neighborhoods · 复制前沿与缺省更新规则](life/loop-rule-control/USAGE.md) | [doi.org](https://doi.org/10.1016/0167-2789%2884%2990256-2) |
| [Writing one byte along a lineage · 给复制中的兰顿环写入一个字节](life/loop-byte/USAGE.md) | [doi.org](https://doi.org/10.1016/0167-2789%2884%2990256-2) |
| [Two replicating lineages meet · 两条复制谱系相遇](life/loop-encounters/USAGE.md) | [doi.org](https://doi.org/10.1016/0167-2789%2884%2990256-2) |
| [Stabilizing a Lenia memory ring · 让Lenia记忆环稳定下来](life/lenia-stability/USAGE.md) | [arxiv.org](https://arxiv.org/abs/1812.05433) |
| [Writing a stationary bit · 原位存储一比特](life/lenia-stationary-memory/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [A circulating four-bit memory · 让异或结果绕回参与加法](life/lenia-circulating-memory/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [Three four-bit operands in one field · 同一格场中的两次四位加法](life/lenia-add-twice/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [Four passes through a serial Lenia adder · 同一台串行加法器，四圈进位](life/lenia-serial/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [A physical carry and a second operation · 四位碰撞算术与后续掩码](life/lenia-carry/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [Single-cell tolerance in a half-adder · 一位半加器的摆放容差](life/lenia-half-adder/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [Programming two gliders by displacement · 两只滑行图案的十六种逻辑](life/lenia-logic/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [A programmable selector and a full adder · 三输入选择器与全加器](life/lenia-selector/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [A three-glider collision relay · 三级碰撞中的中继信号](life/lenia-deflection/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [Copying one signal to four tracks · 一只输入控制四条支路](life/lenia-fanout/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [Four Gray-code phases · 四态格雷码钟](life/lenia-clock/USAGE.md) | [arxiv.org](https://arxiv.org/abs/1812.05433) |
| [A wavefront and a sequence lock · 波前接力与顺序锁](life/lenia-lock/USAGE.md) | [arxiv.org](https://arxiv.org/abs/1812.05433) |
| [Exchanging two stored bits · 交换存好的两个比特](life/lenia-transplant/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [A history-dependent response to a second pulse · 第二击的结果取决于第一击](life/orbium-pulses/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [Sixteen operations on a four-bit word · 四位累加器连续执行十六拍](life/orbium-accumulator/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [Stored instructions in Orbium · 原版Orbium存储程序](life/orbium-program/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [A register cycle with finite carriers · 有限载体下的双寄存器循环](life/orbium-fibonacci/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2609.01348) |
| [A self-clocked cellular computer · 自主时钟与八行程序](life/pulse-computer/USAGE.md) | [arxiv.org](https://arxiv.org/abs/1812.05433) |
| [Branching and counting in Conway’s Life · 生命游戏中的分支与循环](life/life-assembly/USAGE.md) | [github.com](https://github.com/nicolasloizeau/scalable-gol-computer/tree/27d51b386593075d329a27baad5e67ef1488e588) |
| [Two complete output cycles in Conway’s Life · 生命游戏中的两圈斐波那契](life/life-fibonacci/USAGE.md) | [github.com](https://github.com/nicolasloizeau/scalable-gol-computer/tree/27d51b386593075d329a27baad5e67ef1488e588) |
| [Faster single-launch spaceship synthesis · 一次发射的飞船合成时序](life/glider-schedules/USAGE.md) | [conwaylife.com](https://conwaylife.com/forums/viewtopic.php?p=228569#p228569) |
| [A flow network finds a new shortcut · 用旧管道流量感知新捷径](life/slime-routing/USAGE.md) | [pubmed.ncbi.nlm.nih.gov](https://pubmed.ncbi.nlm.nih.gov/17069858/) |
| [How many flow meters are enough? · 最少需要几只流量计](life/slime-sensors/USAGE.md) | [pubmed.ncbi.nlm.nih.gov](https://pubmed.ncbi.nlm.nih.gov/17069858/) |
| [Shortcuts requiring two openings · 两面墙同时打开才有捷径](life/slime-two-walls/USAGE.md) | [pubmed.ncbi.nlm.nih.gov](https://pubmed.ncbi.nlm.nih.gov/17069858/) |
| [Evolving a gait on ice · 从沙地跑到冰面](life/evolved-locomotion/USAGE.md) | [www.karlsims.com](https://www.karlsims.com/evolved-virtual-creatures.html) |
| [Reversing a moving runner · 在奔跑中掉头](life/mid-stride/USAGE.md) | [www.karlsims.com](https://www.karlsims.com/evolved-virtual-creatures.html) |
| [Redistributing launch velocity · 起跑时重新分配速度](life/stride-initial-conditions/USAGE.md) | [www.karlsims.com](https://www.karlsims.com/evolved-virtual-creatures.html) |
| [A runner stalls between two trained surfaces · 两端都能跑，中间地面却会失速](life/surface-transfer/USAGE.md) | [www.karlsims.com](https://www.karlsims.com/evolved-virtual-creatures.html) |

## Scientific prediction · 跨学科预测

| Case · 实验 | Sources · 来源 |
| --- | --- |
| [Ten-day wind from past weather · 只看历史风况的十天预报](science/wind-history/USAGE.md) | [weatherbench2.readthedocs.io](https://weatherbench2.readthedocs.io/en/latest/data-guide.html) |
| [Combine archives without the three comparison forecasts · 排除三家对照模型的风场组合](science/wind-blend/USAGE.md) | [weatherbench2.readthedocs.io](https://weatherbench2.readthedocs.io/en/latest/data-guide.html) |
| [Forecast revisions over the ocean · 从预报修订中估计风场误差](science/wind-revisions/USAGE.md) | [weatherbench2.readthedocs.io](https://weatherbench2.readthedocs.io/en/latest/data-guide.html) |
| [Two forecast cycles for one target · 同一目标时刻的前后两轮预报](science/wind-cycles/USAGE.md) | [weatherbench2.readthedocs.io](https://weatherbench2.readthedocs.io/en/latest/evaluation.html) |
| [Average neighboring seasonal forecasts · 相邻季节的厄尔尼诺预报](science/enso/USAGE.md) | [doi.org](https://doi.org/10.1038/s41586-019-1559-7) |
| [Indian Ocean corrections for winter ENSO forecasts · 用印度洋信号校正冬季厄尔尼诺预报](science/enso-winters/USAGE.md) | [zenodo.org](https://zenodo.org/records/8067393) |
| [Rediscover two orbital periods · 从视向速度找回两颗行星的周期](science/planet-periods/USAGE.md) | [doi.org](https://doi.org/10.1038/378355a0) · [doi.org](https://doi.org/10.1038/nature19106) |
| [Forecasting Proxima Centauri’s radial velocity · 比邻星径向速度预测](science/proxima-velocity/USAGE.md) | [www.nature.com](https://www.nature.com/articles/nature19106) |
| [Weak orbital signals and observing cadence · 观测时间和弱周期信号](science/alpha-centauri/USAGE.md) | [doi.org](https://doi.org/10.1038/nature11572) · [arxiv.org](https://arxiv.org/abs/1510.05598) |
| [Periodic dimming and the Kepler spectrum · 开普勒周期性变暗与频谱信号](science/kepler-spectrum/USAGE.md) | [www.kaggle.com](https://www.kaggle.com/datasets/keplersmachines/kepler-labelled-time-series-data) |
| [Prioritize a pulsar review queue · 脉冲星复核队列](science/pulsar-queue/USAGE.md) | [archive.ics.uci.edu](https://archive.ics.uci.edu/dataset/372/htru2) · [doi.org](https://doi.org/10.6084/m9.figshare.1536472.v1) |
| [Recover a weak pulse from eight moments · 用八列统计量找回弱脉冲](science/pulsar-eight/USAGE.md) | [archive.ics.uci.edu](https://archive.ics.uci.edu/dataset/372/htru2) · [doi.org](https://doi.org/10.6084/m9.figshare.1536472.v1) · [doi.org](https://doi.org/10.1093/mnras/stac086) · [github.com](https://github.com/irfnt/Adaboost-DSNN/tree/bc7a986239e6210573b1a8609051eb0ba5bd55d8) |
| [Restore missing pulsar measurements · 补回原始脉冲星观测](science/pulsar-observations/USAGE.md) | [archive.ics.uci.edu](https://archive.ics.uci.edu/dataset/372/htru2) · [doi.org](https://doi.org/10.6084/m9.figshare.1536472.v1) |
| [Time a merger in two detectors · 用两站记录定位引力波并合时刻](science/gravitational-waves/USAGE.md) | [gwosc.org](https://gwosc.org/) · [doi.org](https://doi.org/10.1103/PhysRevLett.116.061102) |
| [Ranking aftershock locations · 余震空间排序](science/aftershock-maps/USAGE.md) | [www.nature.com](https://www.nature.com/articles/s41586-018-0438-y) |
| [Recovering missing food-web links · 恢复食物网中隐藏的连接](science/food-webs/USAGE.md) | [networks.skewed.de](https://networks.skewed.de/net/mangal) |
| [Predicting metabolic rates for unseen taxa · 预测新分类群的代谢率](science/metabolic-rates/USAGE.md) | [www.nature.com](https://www.nature.com/articles/s41598-024-61595-1) |
| [Whole-target CASP score comparison · CASP整题得分比较](science/casp-targets/USAGE.md) | [predictioncenter.org](https://predictioncenter.org/casp16/) |
| [CASP16 ranking penalties · CASP16排名罚分](science/casp-ranking/USAGE.md) | [predictioncenter.org](https://predictioncenter.org/casp16/) |
| [Paired CASP15 and CASP16 scores · CASP15和CASP16配对得分](science/casp-paired/USAGE.md) | [predictioncenter.org](https://predictioncenter.org/casp16/) |
| [Distinguishing paired ions in double perovskites · 双钙钛矿中的离子配对](science/cation-pairs/USAGE.md) | [github.com](https://github.com/CJBartel/perovskite-stability/tree/965b8de5b379dde09a6cb1f223ae0f0b9d3ce54e) |
| [Testing perovskite predictions on unseen ions · 新离子上的钙钛矿预测](science/unseen-ions/USAGE.md) | [github.com](https://github.com/CJBartel/perovskite-stability/tree/965b8de5b379dde09a6cb1f223ae0f0b9d3ce54e) |
| [Recovering a coupling term from a double pendulum · 从双摆运动找回耦合项](science/double-pendulum/USAGE.md) | [doi.org](https://doi.org/10.1126/science.1165893) |
| [Which gaps separate clusters? · 怎样判断哪段间隙值得切开](science/cluster-cuts/USAGE.md) | [github.com](https://github.com/gagolews/clustering-data-v1/tree/1f187014a812470156d0c7443c33adc077b8c130) |
| [Predicting knot signatures from geometry · 从几何量预测纽结签名](science/knot-signatures/USAGE.md) | [github.com](https://github.com/nhonphan7/pnam) |
| [Where two candidate knot signatures miss · 两个纽结签名候选在哪些情况下会漏掉答案](science/knot-coverage/USAGE.md) | [github.com](https://github.com/google-deepmind/mathematics_conjectures/blob/main/knot_theory.ipynb) |
| [Online bin packing · 在线装箱](science/bin-packing/USAGE.md) | [doi.org](https://doi.org/10.1038/s41586-023-06924-6) · [people.brunel.ac.uk](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/binpackinfo.html) |
| [Reproducing published parameters for English verbs · 复算英语动词演化参数](science/verb-replay/USAGE.md) | [doi.org](https://doi.org/10.1515/cllt-2023-0064) |
| [Forecasting change in English past tense · 预测英语过去式的长期变化](science/verb-forecast/USAGE.md) | [doi.org](https://doi.org/10.1515/cllt-2023-0064) |
| [Which English verbs stay irregular? · 哪些英语动词会保留不规则变化](science/verb-survival/USAGE.md) | [www.nature.com](https://www.nature.com/articles/nature06137) |
| [Predicting the next 500 downloads · 预测接下来的500次下载](science/musiclab/USAGE.md) | [www.princeton.edu](https://www.princeton.edu/~mjs3/salganik_dodds_watts06_full.pdf) |
| [When is an individual bias worth correcting? · 何时值得校正个人偏差](science/crowd-estimates/USAGE.md) | [github.com](https://github.com/stanford-policylab/wisdom-of-crowds/tree/7493738b56016d302d332efa672c6f5a0ccd0cef) |
| [Predicting a mouse’s next choice after a miss · 小鼠落空后会换边吗](science/mouse-choices/USAGE.md) | [doi.org](https://doi.org/10.1016/j.cell.2019.04.027) |
| [Four CORE cognition studies · CORE认知基准的四项任务](science/core-cognition/USAGE.md) | [core-cognition.github.io](https://core-cognition.github.io/core-model/results) |
| [Route habits in maze navigation · 迷宫中的行走习惯](science/maze-habits/USAGE.md) | [github.com](https://github.com/marcelbinz/Llama-3.1-Centaur-70B/tree/f8038fb57e052614a1d0aae3e58bf5cca93da883/generalization) |
| [Tracking individual choices in the apple task · 跟踪摘苹果任务中的个体选择](science/apple-choices/USAGE.md) | [github.com](https://github.com/marcelbinz/Llama-3.1-Centaur-70B/tree/f8038fb57e052614a1d0aae3e58bf5cca93da883/generalization) |
| [Roles and planning in two-stage decisions · 两阶段决策中的角色与规划](science/two-stage-choices/USAGE.md) | [github.com](https://github.com/marcelbinz/Llama-3.1-Centaur-70B/tree/f8038fb57e052614a1d0aae3e58bf5cca93da883/generalization) |
| [Predicting human play in repeated games · 重复博弈中的人类选择](science/repeated-games/USAGE.md) | [github.com](https://github.com/marcelbinz/Llama-3.1-Centaur-70B/tree/f8038fb57e052614a1d0aae3e58bf5cca93da883/generalization) |
| [Repeated prisoners’ dilemmas · 重复囚徒困境锦标赛](science/tournament/USAGE.md) | [github.com](https://github.com/Axelrod-Python/TourExec/tree/498b07394d215ce7d7df5bb7fd3aaa35eeda8317) |

## Engineering experiments · 工程实验

| Case · 实验 | Sources · 来源 |
| --- | --- |
| [A sudden change in a solar temperature probe · 光伏测温探头的突变](engineering/pv-probe/USAGE.md) | EPRI SSRC · [github.com](https://github.com/epri-dev/PV-Subhourly-Clipping) · CC BY 4.0 · [creativecommons.org](https://creativecommons.org/licenses/by/4.0/) · Filtered observations and derived errors / 筛选观测并计算误差 |
| [Infer a cooling axis with eight pairs · 用八对读数辨认风冷主轴](engineering/pv-direction/USAGE.md) | EPRI SSRC · [github.com](https://github.com/epri-dev/PV-Subhourly-Clipping) · CC BY 4.0 · [creativecommons.org](https://creativecommons.org/licenses/by/4.0/) · Filtered observations and derived errors / 筛选观测并计算误差 |
| [Temperature gaps between solar modules · 光伏组件间的温差](engineering/pv-temperature/USAGE.md) | EPRI SSRC · [github.com](https://github.com/epri-dev/PV-Subhourly-Clipping) · CC BY 4.0 · [creativecommons.org](https://creativecommons.org/licenses/by/4.0/) · Filtered observations and derived errors / 筛选观测并计算误差 |
| [Friction in sand-coated pipes · 砂粒粗糙管的摩阻](engineering/rough-pipe/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2004.12163) · [doi.org](https://doi.org/10.1103/PhysRevLett.124.084503) · [ntrs.nasa.gov](https://ntrs.nasa.gov/citations/19930093938) · [github.com](https://github.com/heal-research/pyNeoGP/tree/9d466e88743310d3f9f6442ac6c62ee2c3edfc28/examples/data) |
| [One measurement on a new pipe · 新管壁只测一次压降](engineering/pipe-calibration/USAGE.md) | [arxiv.org](https://arxiv.org/abs/2004.12163) · [doi.org](https://doi.org/10.1103/PhysRevLett.124.084503) |
| [Settling speed from particle silhouettes · 从轮廓预测颗粒沉降速度](engineering/particle-settling/USAGE.md) | [zenodo.org](https://zenodo.org/records/16021332) |
| [Overtopping at a vertical seawall · 直立海堤的越浪量](engineering/vertical-seawall/USAGE.md) | [doi.org](https://doi.org/10.1016/j.coastaleng.2021.103889) · [doi.org](https://doi.org/10.1016/j.coastaleng.2024.104689) · [overtopping-manual.com](https://overtopping-manual.com/eurotop/neural-networks-and-databases/) · [www.overtopping-manual.com](https://www.overtopping-manual.com/assets/downloads/EurOtop_II_2018_Final_version.pdf) |
| [Wave runup across beaches · 跨海滩的波浪爬高](engineering/beach-runup/USAGE.md) | [doi.org](https://doi.org/10.1016/j.coastaleng.2005.12.005) · [doi.org](https://doi.org/10.1016/j.coastaleng.2018.10.006) · [github.com](https://github.com/chrisleaman/py-wave-runup/tree/6789370e90b7de61b214e613d2c4396908bec75a) · [nhess.copernicus.org](https://nhess.copernicus.org/articles/19/2295/2019/) · [www.sciencedirect.com](https://www.sciencedirect.com/science/article/pii/S0378383916301697) |
| [Stream power and mobile bed fraction · 水流功率与河床活动比例](engineering/bedload-power/USAGE.md) | [esurf.copernicus.org](https://esurf.copernicus.org/articles/11/681/2023/) · [doi.org](https://doi.org/10.5281/zenodo.7641313) |
| [Where to take four sediment samples · 四次测沙该挑什么水情](engineering/four-samples/USAGE.md) | [esurf.copernicus.org](https://esurf.copernicus.org/articles/11/681/2023/) · [doi.org](https://doi.org/10.5281/zenodo.7641313) |
| [Sediment memory in two Alpine streams · 两条山溪的输沙记忆](engineering/stream-memory/USAGE.md) | [www.envidat.ch](https://www.envidat.ch/metadata/sediment-transport-observations-in-swiss-mountain-streams) |
| [Update sediment transport with changes in flow · 用水力变化更新输沙量](engineering/hydraulic-changes/USAGE.md) | [www.envidat.ch](https://www.envidat.ch/metadata/sediment-transport-observations-in-swiss-mountain-streams) |
| [Five-minute transport in Arroyo de los Pinos · 洛斯皮诺斯河五分钟输沙量](engineering/pinos/USAGE.md) | [creativecommons.org](https://creativecommons.org/licenses/by/4.0/) · [doi.org](https://doi.org/10.1029/2024JF007761) · [doi.org](https://doi.org/10.1029/2025WR040371) · [doi.org](https://doi.org/10.5281/zenodo.13357002) · [doi.org](https://doi.org/10.5281/zenodo.18697740) · [zenodo.org](https://zenodo.org/records/13357002) |
| [Four time scales of river memory · 四种时间尺度的河床记忆](engineering/river-history/USAGE.md) | [zenodo.org](https://zenodo.org/records/23339060) · [zenodo.org](https://zenodo.org/records/6202732) |
| [Sediment stored between flood peaks · 两次洪峰之间的泥沙库存](engineering/flood-storage/USAGE.md) | [doi.org](https://doi.org/10.1029/2023WR035406) · [doi.org](https://doi.org/10.1029/2024JF007772) · [doi.org](https://doi.org/10.6084/m9.figshare.22810439.v2) · [esurf.copernicus.org](https://esurf.copernicus.org/articles/14/115/2026/) · [ndownloader.figshare.com](https://ndownloader.figshare.com/files/40551113) · [www.bedloadweb.com](https://www.bedloadweb.com/Les%20equations.pdf) |
| [Steel strain before loading · 加载前的钢筋应变](engineering/initial-strain/USAGE.md) | [doi.org](https://doi.org/10.3151/jact.6.45) · [doi.org](https://doi.org/10.3151/jact.14.229) |
| [How much load remains after a diagonal crack? · 斜裂后还能承受多少荷载](engineering/crack-reserve/USAGE.md) | [doi.org](https://doi.org/10.3151/jact.6.45) · [doi.org](https://doi.org/10.3151/jact.14.229) |
| [Compression steel after diagonal cracking · 斜裂后的受压钢筋](engineering/compression-steel/USAGE.md) | [www.jstage.jst.go.jp](https://www.jstage.jst.go.jp/article/jsceje/65/2/65_2_178/_article/-char/ja) |
| [Limit the estimated reserve after cracking · 限制裂后储备的估计值](engineering/reserve-limit/USAGE.md) | [constructii.incd.ro](https://constructii.incd.ro/Archive/2014-2/Constructii_2014_Vol.15_No.2_ID2014150202.pdf) · [data.mendeley.com](https://data.mendeley.com/datasets/ghn9z27z6b/1) · [doi.org](https://doi.org/10.3151/jact.14.229) · [doi.org](https://doi.org/10.3151/jact.6.45) · [engineering.purdue.edu](https://engineering.purdue.edu/) · [eprints.lib.hokudai.ac.jp](https://eprints.lib.hokudai.ac.jp/dspace/bitstream/2115/54265/1/easec13-B-6-4.pdf) |
| [Crack position and failure mode · 裂缝位置与破坏模式](engineering/crack-location/USAGE.md) | [www.jstage.jst.go.jp](https://www.jstage.jst.go.jp/article/jsceje/65/2/65_2_178/_article/-char/ja) |
| [Peak shear on an external series · 外部试验中的梁峰值剪力](engineering/beam-transfer/USAGE.md) | [engineering.purdue.edu](https://engineering.purdue.edu/) · [ibeton.epfl.ch](https://ibeton.epfl.ch/Publications/Theses/Cavagnis/These_EPFL_8216_Cavagnis.pdf) · [link.springer.com](https://link.springer.com/article/10.1007/s40069-016-0168-1) · [pmc.ncbi.nlm.nih.gov](https://pmc.ncbi.nlm.nih.gov/articles/PMC12155873/) · [www.jstage.jst.go.jp](https://www.jstage.jst.go.jp/article/jact/14/5/14_229/_pdf) · [www.jstage.jst.go.jp](https://www.jstage.jst.go.jp/article/jsceje/65/2/65_2_178/_pdf) |
| [Predict crack opening along a beam · 预测不同高度的裂缝开口](engineering/crack-profile/USAGE.md) | [doi.org](https://doi.org/10.1038/s41597-026-08662-6) · [zenodo.org](https://zenodo.org/records/18770146) |
| [Calibrating copper boiling curves · 标定铜面的沸腾曲线](engineering/copper-series/USAGE.md) | [doi.org](https://doi.org/10.1007/s42757-022-0134-x) · [doi.org](https://doi.org/10.1016/j.ijthermalsci.2024.109240) · [doi.org](https://doi.org/10.3390/nano12152611) · [doi.org](https://doi.org/10.3390/nano12224032) · [doi.org](https://doi.org/10.3390/nano14030311) · [handbook.ashrae.org](https://handbook.ashrae.org/handbooks/F25/SI/f25_Ch05/f25_Ch05_si.aspx) |
| [High-flux temperature on bare copper · 光滑裸铜高热流下的温度](engineering/bare-copper/USAGE.md) | [doi.org](https://doi.org/10.3390/en14113062) · [doi.org](https://doi.org/10.3390/en19153460) · [doi.org](https://doi.org/10.3390/en15093108) |
| [When oxidation changes the cooler surface · 氧化前后散热优势的反转](engineering/copper-oxide/USAGE.md) | [www.mdpi.com](https://www.mdpi.com/2311-5521/10/11/303) |
| [Forecast the cooling of oxidized copper · 预测氧化铜柱的降温](engineering/copper-recovery/USAGE.md) | [www.mdpi.com](https://www.mdpi.com/2311-5521/10/11/303) |
| [Cooling curves in two microchannel devices · 两台微通道装置上的降温曲线](engineering/channel-cooling/USAGE.md) | [mountainscholar.org](https://mountainscholar.org/items/0372b81f-fcd9-4a60-b9c4-17629534488b/full) |
| [Wetting fronts with different starting times · 润湿前沿的起始时间](engineering/wetting-fronts/USAGE.md) | [arxiv.org](https://arxiv.org/abs/cond-mat/0506481) · [pmc.ncbi.nlm.nih.gov](https://pmc.ncbi.nlm.nih.gov/articles/PMC10282574/) |

## Planetary environments · 地外自然史

| Case · 实验 | Sources · 来源 |
| --- | --- |
| [Penetration resistance at the Huygens landing site · 惠更斯号在土卫六着陆时的贯入阻力](worlds/titan/USAGE.md) | [pds.nasa.gov](https://pds.nasa.gov/ds-view/pds/viewProfile.jsp?dsid=HP-SSA-SSP-3%2F4-DESCENT-V1.0) |
| [Five filter panels in an ice-covered ocean · 冰下海洋中的五片滤扇](worlds/ocean/USAGE.md) | [doi.org](https://doi.org/10.1594/PANGAEA.755949) |
| [A leaf at the edge of a permanent shadow · 固定斜阳下的三段折叶](worlds/canopy/USAGE.md) | [www.as.utexas.edu](https://www.as.utexas.edu/astronomy/education/spring02/scalo/heath.pdf#page=10) |
| [Distinguishing vegetation from minerals · 区分植物和矿物的地表光谱](worlds/spectra/USAGE.md) | [doi.org](https://doi.org/10.5066/F7RR1WDJ) |

## Learning from examples · 从示例中学习

| Case · 实验 | Sources · 来源 |
| --- | --- |
| [Stop supervision or next-token imitation? · 学习停走还是逐词模仿](learning/stop-supervision/USAGE.md) | [arxiv.org](https://arxiv.org/html/2609.38997v1#S2) |
| [Learning when to stop from incorrect graph walks · 转移全错的轨迹如何教会模型停走](learning/wrong-traces/USAGE.md) | [arxiv.org](https://arxiv.org/html/2609.38997v1#S2) |
| [Next-name ranking on fixed prefixes · 固定正确前缀时下一人怎么排](learning/prefix-probe/USAGE.md) | [arxiv.org](https://arxiv.org/html/2609.38997v1#S2) |
| [Swapping the destinations of the second edges · 对调第二步的去向](learning/edge-switch/USAGE.md) | [arxiv.org](https://arxiv.org/html/2609.38997v1#S2) |
| [Learning from equivalent list programs · 从等价的列表程序中学习](learning/cawl-rewrites/USAGE.md) | Synthetic list programs generated by the included Cawl curriculum code. See tables/records.json for seeds and observations. |
| [When equivalent programs teach different lessons · 等价程序如何改变下一代学到的操作](learning/cawl-swaps/USAGE.md) | Synthetic list programs generated by the included Cawl curriculum code. See tables/records.json for seeds and observations. |
| [When a missing operation can be restored · 何时补回丢失的操作](learning/cawl-repair/USAGE.md) | Synthetic list programs generated by the included Cawl curriculum code. See tables/records.json for seeds and observations. |
| [Testing pooled rewrites on 48 new curricula · 在48套新课程上检验等价改写](learning/cawl-fresh/USAGE.md) | Synthetic list programs generated by the included Cawl curriculum code. See tables/records.json for seeds and observations. |
