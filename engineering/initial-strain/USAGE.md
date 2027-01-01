# Steel strain before loading

![Steel strain before loading](figure.png)

Adding initial strain lowered peak shear stress MAPE from 18.92% to 7.18% when holding out concrete mixes within the study.

Both models use size. The second also sees the strain in the bottom bars before the test. The evaluation records and research code are in Concrete/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 加载前的钢筋应变

在同一研究内按混凝土配合比留出，加入初应变后峰值剪应力MAPE从18.92%降至7.18%。

两式都使用尺寸，第二式另用试验前底部纵筋的应变。 评测记录和研究代码在Concrete/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://doi.org/10.3151/jact.6.45 · https://doi.org/10.3151/jact.14.229

## Figure · 图示

The dashed line marks exact agreement. The same observations appear in both panels.

两个面板使用相同测量值，虚线表示预测与实测相符。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
