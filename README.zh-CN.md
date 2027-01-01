[English](README.md) · **简体中文**　　[全部128个实验](EXPERIMENTS.zh-CN.md) · [复算方法](#本地复算) · [数据](DATA.md) · [参考文献](SOURCES.md)

# 启发式学习的128个实验

![夕阳下，一只鹈鹕用红笔画出月球轨道，笔尖的像素变成游动的人工生命。](figures/pelican.png)

一件物品到了，必须立刻决定放进哪个箱子。还不知道下一件是什么，怎样才能尽量少用箱子？

我们试了一条规则。把物品放进某个箱子之前，先看看会剩多少空间，再看看其他箱子里有多少和它大小相近的空隙。这样做，能给接下来不同大小的物品多留几种选择。在OR4的20道在线装箱题上，这条规则对DeepMind的FunSearch取得了**18胜2平**。

我们把这类能反复使用的解题经验称为启发式。这批实验探索了怎样找到这些规则、它们能解决哪些问题，以及换一批数据或换一个环境后，哪些规则仍然有用。

## 从在线装箱到食物网

[![A 在线装箱，B 纽结签名，C 人类选择，D 食物网中的缺失连接](figures/algorithms.png)](figures/algorithms.png)

- **A　[在线装箱](science/bin-packing/USAGE.md)**　OR4上，我们比《Nature》发表的FunSearch少用了37个箱子。固定规则后再生成100组新序列，每组1,000件物品，我们少用了137个箱子。另两组公开题OR1和OR2上，FunSearch分别少用2个和1个箱子。
- **B　[纽结签名](science/knot-signatures/USAGE.md)**　从几何量预测纽结签名，在DeepMind的公开划分上超过了其《Nature》论文中的神经网络。再用PNAM的公开划分，单看训练和验证时都没见过的体积，我们的准确率为**91.09%**，PNAM8为85.96%。
- **C　人类决策**　在[摘苹果](science/apple-choices/USAGE.md)、[走迷宫](science/maze-habits/USAGE.md)、[两阶段决策](science/two-stage-choices/USAGE.md)和[重复博弈](science/repeated-games/USAGE.md)中，我们的专用程序只对可选动作打分。四项任务的对数损失都低于《Nature》发表的Centaur-70B的全词表得分。
- **D　[食物网](science/food-webs/USAGE.md)**　隐去29张食物网中的部分捕食关系，每次只看前十项预测。我们平均找回**6.50条**，超过了《Nature》的层次随机图、《Nature Communications》的L3和《PNAS》的结构扰动法。

在[小鼠未获奖励后的选择](science/mouse-choices/USAGE.md)上，我们超过了根据《Cell》论文复建的两种行为模型。我们重建了[阿克塞尔罗德第二届囚徒困境锦标赛](science/tournament/USAGE.md)的参赛阵容，针对这批对手设计的策略在100次重赛中都排在第一，超过了当年的冠军“以牙还牙”。

## 预测十天后的风，找回行星的公转周期

[![A 全球风场误差，B 两颗系外行星的轨道，C 余震分布，D 双摆预测](figures/science.png)](figures/science.png)

- **A　[十天风场预报](science/wind-history/USAGE.md)**　在季节常态上加上过去两周平均风况距平的十分之一。用WeatherBench 2的5.625°网格评测全球10米风，2020年和2022年的风矢量均方根误差都低于GraphCast（《Science》）和盘古气象（《Nature》）。图中蓝色区域我们的误差更低，橙色区域GraphCast更低。
- **B　[行星轨道](science/planet-periods/USAGE.md)**　只用最早的37次和160次视向速度观测，我们分别找回了飞马座51b的**4.229天**和比邻星b的**11.185天**公转周期。
- **C　[余震位置](science/aftershock-maps/USAGE.md)**　在用于开发规则的57张原论文地图上，加入相对位置和深度后，合并AUROC从《Nature》原网络的0.849升至0.872。另取37张地图，我们的规则在其中29张上超过了先前的树模型。
- **D　[双摆](science/double-pendulum/USAGE.md)**　把方程里一个常数系数换成随两根杆的夹角变化的系数。预测0.25秒后的姿态时，两条实测轨迹的平均角误差分别从30.88°和69.36°降到2.52°和3.83°。

[组合其他模型的存档预报](science/wind-blend/USAGE.md)，我们在十天风场误差上分别超过了2020年的GenCast集合均值和2022年的Aurora。我们还改进了[FGN风场预报](science/wind-cycles/USAGE.md)和[厄尔尼诺季节预报](science/enso/USAGE.md)。沿用半人马座α星B的观测时刻，我们在[模拟行星信号检出](science/alpha-centauri/USAGE.md)中超过了《Nature》2012年的谐波模型。其他实验包括[脉冲星筛选](science/pulsar-eight/USAGE.md)和[引力波事件定位](science/gravitational-waves/USAGE.md)。

### 其他论文对照

| 问题 | 我们在这项测试中超过的对照 |
| --- | --- |
| [已知类别数时怎样聚类](science/cluster-cuts/USAGE.md) | Genie和《Science》密度峰算法的自动选峰版 |
| [怎样预测训练中未见过的哺乳动物类群的代谢率](science/metabolic-rates/USAGE.md) | 按目留出、隐藏体温时，重新拟合的《Nature》体重标度模型 |
| [哪些英语动词保留了不规则过去式](science/verb-survival/USAGE.md) | 按韵组留出时，依据《Nature》词频规律建立的基准 |
| [含陌生阳离子的钙钛矿](science/unseen-ions/USAGE.md)与[双钙钛矿](science/cation-pairs/USAGE.md) | 六次划分平均得分超过《Science Advances》的容忍因子τ。双钙钛矿上超过了使用《PNAS》几何特征和电荷差的同类分类器 |
| [单序列蛋白质结构选择](science/casp-targets/USAGE.md) | 在9条CASP开发链上，按整链平均Cα-lDDT比较，超过了同样只用单条序列的AlphaFold2模型3 |

## 用两片凸轮写字，用五片凸轮校正月相

[![A 机械月相仪，B 双凸轮写字机，C 海滩兽，D 等重桥梁](figures/inventions.png)](figures/inventions.png)

- **A　[机械月相仪](inventions/moon/USAGE.md)**　用齿轮给出平均月相周期，再用五片凸轮修正转速。对照NASA从2026至2100年的3,711次月相事件，仿真平均绝对时差从匀速轮系的488.29分钟降到**8.81分钟**。经典五项模型为9.26分钟。
- **B　[写字机](inventions/writer/USAGE.md)**　一片凸轮控制左右，另一片控制上下。沿着滚子扫过的区域重画轮廓，让笔尖在转角减速，26个英文字母的平均落笔均方根误差从127.91微米降至**3.34微米**。下载后可以[用自己的笔迹试一试](inventions/writer/studio.html)。
- **C　[海滩兽](inventions/walker/USAGE.md)**　保留腿形和步长，改变传动速度，让脚踩地时的水平漂移从2.863毫米减至0.395毫米。
- **D　[桥梁](inventions/bridge/USAGE.md)**　把同样多的材料重新分布到桥身上。移动载荷下的峰值柔度从140.14降至133.92。

我们还改进了[差分机的进位机构](inventions/carry/USAGE.md)、[LInK写字连杆](inventions/bars/USAGE.md)、[太阳能减反膜](inventions/solar/USAGE.md)和[AutoNumerics-Zero的指数近似](inventions/numeric/USAGE.md)。工程实验覆盖[波浪爬高](engineering/beach-runup/USAGE.md)、[管道摩阻](engineering/rough-pipe/USAGE.md)、[河流输沙](engineering/river-history/USAGE.md)和[混凝土梁开裂](engineering/crack-profile/USAGE.md)等问题。

## 让人工生命做加法

在Lenia里，游动的图案相撞就能进行逻辑运算。把结果沿固定路径送回来，它又能参与下一次加法。我们让[四位累加器](life/orbium-accumulator/USAGE.md)连续运算16步，256组测试中每一步的结果和进位都与预期一致。

[![A 自带时钟的16位计算机，B Orbium受到两次刺激，C 兰顿环复制，D 冰面运动](figures/life.png)](figures/life.png)

- **A　[16位计算机](life/pulse-computer/USAGE.md)**　在我们设计的三维连续元胞自动机里，每个细胞只看自己和六个邻居。把细胞排列成时钟、存储器和运算电路，机器就能自己读取指令，逐项算出斐波那契数列。
- **B　[Orbium的记忆](life/orbium-pulses/USAGE.md)**　给两组相同的起点施加方向相反的刺激，24步后再施加完全相同的第二次刺激。一组64次全部存活，另一组的存活数为零。
- **C　[兰顿环](life/loop-inheritance/USAGE.md)**　复制时，子代能继承亲代的间距。沿着同一条谱系逐代[写入一个字节](life/loop-byte/USAGE.md)，256种取值都能读回来。
- **D　[冰面步态](life/evolved-locomotion/USAGE.md)**　在沙地上选拔60代，再在冰面上选拔60代。八条种系在冰面上都跑得更远，在沙地上都跑得更近。图中展示了其中一条种系。

其他实验从[黏菌寻找新捷径](life/slime-routing/USAGE.md)和[生命游戏中的程序](life/life-assembly/USAGE.md)，延伸到[惠更斯号着陆记录](worlds/titan/USAGE.md)、[土卫二冰下海洋的滤食模型](worlds/ocean/USAGE.md)、[固定光源下的植物竞争](worlds/canopy/USAGE.md)和[矿物与植被的光谱](worlds/spectra/USAGE.md)。

## 全部实验

[实验目录](EXPERIMENTS.zh-CN.md)把每项结果、科研图、复算步骤和首次提交放在一起。

| 方向 | 实验数 |
| --- | ---: |
| [跨学科预测](EXPERIMENTS.zh-CN.md#跨学科预测) | 39 |
| [人工生命](EXPERIMENTS.zh-CN.md#人工生命) | 34 |
| [工程实验](EXPERIMENTS.zh-CN.md#工程实验) | 28 |
| [发明创造](EXPERIMENTS.zh-CN.md#发明创造) | 15 |
| [从示例中学习](EXPERIMENTS.zh-CN.md#从示例中学习) | 8 |
| [地外自然史](EXPERIMENTS.zh-CN.md#地外自然史) | 4 |

## 本地复算

在仓库根目录用Python 3.10或更高版本运行。三条命令依次抽查六个方向、复算装箱和累加器、复算全部实验。

```sh
python3 -B verify.py --quick
python3 -B verify.py science/bin-packing life/orbium-accumulator
python3 -B verify.py
```

这些命令先校验文件，再用Python标准库从随附记录重新计分或重放实验。完整训练、仿真和重绘所需的输入与依赖见各实验的`USAGE.md`和[数据说明](DATA.md)。

[上一批启发式学习实验](https://github.com/koriyoshi2041/heuristic-learning-experiments) · [研究与数据来源](SOURCES.md)
