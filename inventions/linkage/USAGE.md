# A straight-line Hoeken linkage

![A straight-line Hoeken linkage](figure.png)

At a 100 mm stroke over 120°, peak-to-valley motion fell from 9.996 to 9.250 µm relative to Norton’s tabulated design.

The design equalizes alternate peaks and troughs. The exact lower bound applies to the full-rotation family with AB = DB = BP, frame-to-crank ratio 1 < g ≤ 4 and common link-to-crank ratio 2r > g + 1. The check runs the algebraic certificate, evaluates the sampled stroke and replays 1,024 simulated assemblies per design. Three height measurements and a stroke measurement lowered median deviation from 20.65 to 10.54 µm for the new linkage.

[demo.html](demo.html) · [dimensions.csv](dimensions.csv) · [trajectory.csv](trajectory.csv) · [证明.md](证明.md) · [unseen_summary.csv](unseen_summary.csv)

## Figure / 图注

The pen heights are referenced to mid-stroke. Equalizing the extrema reduces the range from 9.996 to 9.250 µm.

以行程中点为高度基准。调平波峰和波谷后，笔尖起伏从9.996降至9.250微米。

Rebuild the figure / 重新绘图　`python3 -B plot.py` (NumPy, Matplotlib)

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 用四根杆画直线

在120°工作段画100毫米直线，峰谷差由Norton教材方案的9.996微米降至9.250微米。

调节杆长，使波峰和波谷分别等高。下界适用于能整圈转动、AB＝DB＝BP、机架与曲柄比1＜g≤4且等长段与曲柄比满足2r＞g＋1的机构。程序执行代数证明、重算行程，并复核每种设计1,024套仿真装配。测量三处高度和一次行程后，新机构的偏差中位数从20.65降至10.54微米。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　NumPy, SciPy

```sh
python3 -B certificate.py
python3 -B linkage.py
python3 -B compare.py
```

## Sources and inputs / 数据与来源

- [Norton · Table 3-1 and Fig. 3-30](https://www.robotpark.com/academy/LR/51011_Hoekens_Linkage.pdf)
