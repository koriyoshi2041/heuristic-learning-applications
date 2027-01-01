# Temperature gaps between solar modules

![Temperature gaps between solar modules](figure.png)

On the fixed rack the directional rule reduced gap RMSE from 0.796 to 0.670 °C. A tree model scored 0.634 °C.

Fit on earlier years. Pool squared errors over valid minutes, retaining the separate tracker results. The evaluation records and research code are in pv/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 光伏组件间的温差

固定架上，方向项使温差RMSE从0.796降到0.670°C，树模型为0.634°C。

用早期年份拟合，按有效分钟数汇总平方误差，另附跟踪架结果。 评测记录和研究代码在pv/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

EPRI SSRC · https://github.com/epri-dev/PV-Subhourly-Clipping · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · Filtered observations and derived errors / 筛选观测并计算误差

## Figure · 图示

Bars use the available test months in each year on the fixed rack.

各柱使用固定架在该年有记录的测试月份。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。

## Rebuild from source data · 从源数据重跑

Run in a working copy of this case. The scripts write new tables in place. Install curl, cc, NumPy, pandas, SciPy, pyarrow, scikit-learn. The first two scripts verify SSRC02–07 and SSRC09 at the [pinned EPRI revision](https://github.com/epri-dev/PV-Subhourly-Clipping/tree/96a40ee82bbe25f580f186f2ac99368e8a2e42bf) and produce `panels.npz` for all three solar cases. The next four fit the models, evaluate each year and rebuild `summary.csv` with day-level bootstrap intervals.

在本案例的工作副本中运行，脚本会重新生成同名表格。依赖为curl, cc, NumPy, pandas, SciPy, pyarrow, scikit-learn。前两个脚本校验[EPRI指定版本](https://github.com/epri-dev/PV-Subhourly-Clipping/tree/96a40ee82bbe25f580f186f2ac99368e8a2e42bf)的SSRC02至07和SSRC09，为三个光伏实验生成共用的`panels.npz`。后四个脚本拟合模型、逐年评估，生成带逐日自助法区间的`summary.csv`。

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd pv
python3 -B fetch.py
python3 -B prep.py
python3 -B thermal.py
python3 -B select_form.py
python3 -B evaluate.py
python3 -B axes.py
cd ..
python3 -B check.py
```
