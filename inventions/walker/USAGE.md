# A variable-speed drive for a Jansen leg

![A variable-speed drive for a Jansen leg](figure.png)

Two pin-and-slot stages cut simulated stance drift from 2.863 to 0.395 mm while preserving a 56.13 mm stride. A third stage reached 0.319 mm.

The Planex2D linkage and leg lengths stay fixed. The body advances uniformly from 290° to 440° of input rotation. Drift is the range of the foot’s horizontal displacement relative to that motion. The check solves each joint at 30,001 input angles and checks 512 paired dimensional perturbations. The two-stage design wins every pair. With 0.05 mm extra slot width and forward wall contact, drift is 0.406 mm.

[demo.html](demo.html) · [motor.json](motor.json) · [comparison.csv](comparison.csv) · [hardware/slots.pdf](hardware/slots.pdf)

## Figure / 图注

The same Jansen leg follows a 56.13 mm stride. Two slotted stages reduce peak-to-peak horizontal drift during stance.

保持同一副连杆与56.13毫米步长，两级销槽传动缩小了支撑段的水平漂移。

Rebuild the figure / 重新绘图　`python3 -B plot.py` (NumPy, Matplotlib)

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 给海滩兽的腿加上变速器

两级销槽传动保持56.13毫米步长，把支撑段水平漂移从2.863降至0.395毫米。三级版降至0.319毫米。

固定Planex2D算例的杆长与连接方式。输入角从290°到440°时，机身匀速前进。以脚尖相对机身匀速运动的水平位置偏差峰谷差计漂移。程序在30,001个输入角重算各关节，并核对512组配对尺寸扰动，两级版逐组胜出。槽宽多留0.05毫米、正向贴壁时为0.406毫米。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　NumPy, SciPy

```sh
python3 -B validate.py
python3 -B hardware/drive.py
```

## Sources and inputs / 数据与来源

- [Planex2D · Jansen linkage](https://planex2d.org/docs/examples/jansen-linkage.html)
- [Boim · alternative geometries](https://boim.com/Walkin8r/Favorites/)
