[English](README.md) · [**简体中文**](README.zh-CN.md)　 /　 [实验目录](EXPERIMENTS.zh-CN.md) · [数据](DATA.md) · [来源](SOURCES.md)

# 启发式学习实验

![一只鹈鹕掠过落日下的群山，用红笔画出月球轨道，笔尖的像素变成游动的人工生命。](figures/pelican.png)

我们用启发式设计机器、构造人工生命、预测自然现象，也研究模型怎样从例子里学到新的规则。[浏览六个方向的128个实验](EXPERIMENTS.zh-CN.md)。

[会计算的人工生命](life/pulse-computer/USAGE.md) · [十天风场预报](science/wind-history/USAGE.md) · [机械月相仪](inventions/moon/USAGE.md) · [在线装箱](science/bin-packing/USAGE.md)

## 两片凸轮能写字吗？

两片转动的凸轮就能写出字母B。一片管笔尖左右移动，另一片管上下移动。两片凸轮的轮廓该怎么画？

[![仿真写出的字母B、两片凸轮的轮廓与26个字母的误差](inventions/writer/figure.png)](inventions/writer/USAGE.md)

沿着凸轮滚动的滚子半径是4毫米。把目标轮廓上每一点的半径都减去4毫米，写26个字母时，平均落笔均方根误差有127.91微米。滚子会提前碰到旁边的轮廓。我们沿着滚子扫过的区域重新画出边界，再让笔尖在转角减速。用平滑凸轮仿真，误差降到了**3.34微米**。

[查看写字机构](inventions/writer/USAGE.md) · [克隆后用自己的笔迹试一试](inventions/writer/studio.html)

## 第一次进位没传回来，结果会怎样？

在Lenia模拟中，同样四个碰撞位置每圈算一位，进位信号绕回起点，参与下一圈计算。我们先算了一次15＋1，再重跑一遍，只清除第一次回传的进位。

[![串行加法器四圈的读数，分别保留和清除第一次进位](life/lenia-serial/figure.png)](life/lenia-serial/USAGE.md)

答案从**16变成了14**。我们改变两个加数、初始进位和每圈的回传方式，遍历41,472种组合，995,328次读口结果都与预期的比特一致。

[复算串行加法器](life/lenia-serial/USAGE.md) · [查看运动图案如何保存记忆](life/lenia-circulating-memory/USAGE.md)

## 浏览实验

每个实验从一个具体问题出发。做天气预报时，可以怎样利用上一轮预报？估算洪水带走的泥沙时，能否算上低水期留在河床里的部分？程序有几种等价写法时，能否从中找到下一题用得上的操作？目录里每项结果都能点开看对应的科研图、实验记录和独立提交。

| 方向 | 案例 |
| --- | ---: |
| [发明创造](EXPERIMENTS.zh-CN.md#发明创造) | 15 |
| [人工生命](EXPERIMENTS.zh-CN.md#人工生命) | 34 |
| [跨学科预测](EXPERIMENTS.zh-CN.md#跨学科预测) | 39 |
| [工程实验](EXPERIMENTS.zh-CN.md#工程实验) | 28 |
| [地外自然史](EXPERIMENTS.zh-CN.md#地外自然史) | 4 |
| [从示例中学习](EXPERIMENTS.zh-CN.md#从示例中学习) | 8 |

## 离线复算

使用Python 3.10或更高版本，在仓库根目录运行。下面三条命令依次抽查每个方向、单独复算写字机和串行加法器、复算全部实验。

```sh
python3 -B verify.py --quick
python3 -B verify.py inventions/writer life/lenia-serial
python3 -B verify.py
```

每条命令先检查文件校验和。各案例的`check.py`用标准库读取随附记录，复算指标或重放实验。完整模拟、训练与重绘需要的输入和工具见[数据说明](DATA.md)与各目录的`USAGE.md`。在本地用浏览器打开配套HTML，可以操作其中的交互实验。

[上一批启发式学习实验](https://github.com/koriyoshi2041/heuristic-learning-experiments)
