# A spring cam for the Difference Engine

![A spring cam for the Difference Engine](figure.png)

In a bench model of the lock releases, nominal peak mainshaft torque fell from 4.51 to 2.17 N·m. Reducing preload eliminated reverse torque in 1,024 sampled misalignments.

Release intervals come from Science Museum timing drawings. Forces are explicit model assumptions in `assist.py`. A double-speed cam stores energy in a spring between peaks. Direct inversion minimizes nominal peak torque but produces reverse torque under perturbations. The spline design maintains positive resistance over the design envelope. In the shifted-load test, lowering preload from 60 to 28 N yielded a median peak reduction of 21.69%. The checker reconstructs torque from the radial profile and verifies the paired test counts.

[demo.html](demo.html) · [comparison.csv](comparison.csv) · [bench/cam.svg](bench/cam.svg) · [bench/guard.csv](bench/guard.csv)

## Figure / 图注

The nominal release curve and 1,024 perturbed runs separate torque reduction from the risk of reverse drive.

左图展示标称解锁扭矩，右图用1,024次偏位试验比较两档预紧力下的反推风险。

Rebuild the figure / 重新绘图　`python3 -B plot.py` (NumPy, Matplotlib)

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 差分机主轴的弹簧补偿凸轮

在解锁负载台架模型中，标称主轴峰值扭矩从4.51降到2.17牛米。降低预紧力后，1,024组偏装样本中反推由143组降至0组。

解锁时序来自科学博物馆复造图，力值设定见assist.py。倍速凸轮在两个峰之间给弹簧储能。直接反求的标称峰值更低，扰动下会反推。样条轮廓在设计负载范围内保持正向阻力。偏位负载测试中，预紧力从60调到28牛时，峰值降幅中位数为21.69%。程序由轮廓半径和导数重算扭矩并核对配对样本。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　NumPy, SciPy

```sh
python3 -B optimize.py
python3 -B test.py
python3 -B adjust.py
python3 -B bench/verify.py
python3 -B bench/guard.py
```

## Sources and inputs / 数据与来源

- [Science Museum · Difference Engine No. 2 technical description](https://www.sciencemuseum.org.uk/sites/default/files/2023-09/DE2_Technical_Description.pdf)
- [Science Museum · user manual](https://www.sciencemuseum.org.uk/sites/default/files/2023-08/User_Manual_PDF_Vsn_1.1_Final_SEC1.pdf)
