# Recovering a coupling term from a double pendulum

![Recovering a coupling term from a double pendulum](figure.png)

Mean angular error at 0.25 s fell from 30.88° to 2.52° on one trace and from 69.36° to 3.83° on the other.

Among 24 edits, the search replaced a constant velocity cross-term with uv cos(a−b), then refit the coefficients. The last 40% of each trace supplies the overlapping test windows. Each forecast restarts from an observed state. The search code expects the original invar_datasets.zip.


**Figure 1.** Each line shows the mean wrapped angle error across both arms at successive forecast origins. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

### Rebuild from source

Use NumPy and the [archived measurements](https://github.com/VseMeshkov/func-dataanalysys_interventions_lab2/blob/eb3f8662da6c41dc1d99d3631adb71d03baae830/data/invar_datasets.zip).

```sh
cd method
curl -fL https://raw.githubusercontent.com/VseMeshkov/func-dataanalysys_interventions_lab2/eb3f8662da6c41dc1d99d3631adb71d03baae830/data/invar_datasets.zip -o invar_datasets.zip
python3 -B discover.py
python3 -B improve.py
python3 -B test.py
python3 -B transfer.py
```

[Source and benchmark](https://doi.org/10.1126/science.1165893)

## 从双摆运动找回耦合项

约0.25秒后的平均角度误差在两条实测轨迹上分别从30.88°降到2.52°、从69.36°降到3.83°。

程序从24种局部改动中选出uv cos(a−b)，重新拟合系数。每段末尾40%提供测试窗口，每次从实测状态开始预测。窗口之间存在重叠。搜索代码读取原始invar_datasets.zip。


**图 1.** 横轴为各次预测的起点，纵轴为两根杆的平均环形角误差。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

### 从原始输入重跑

使用NumPy和[实测归档](https://github.com/VseMeshkov/func-dataanalysys_interventions_lab2/blob/eb3f8662da6c41dc1d99d3631adb71d03baae830/data/invar_datasets.zip)。

```sh
cd method
curl -fL https://raw.githubusercontent.com/VseMeshkov/func-dataanalysys_interventions_lab2/eb3f8662da6c41dc1d99d3631adb71d03baae830/data/invar_datasets.zip -o invar_datasets.zip
python3 -B discover.py
python3 -B improve.py
python3 -B test.py
python3 -B transfer.py
```

[原始资料与基准](https://doi.org/10.1126/science.1165893)
