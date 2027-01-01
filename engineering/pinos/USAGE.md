# Five-minute transport in Arroyo de los Pinos

![Five-minute transport in Arroyo de los Pinos](figure.png)

On 181 five-minute pairs, mean absolute log error was 0.397 versus 0.481 for persistence and 0.426 for ARX.

Fit on earlier floods and compare adjacent blocks on nine later test dates. The evaluation records and research code are in los_pinos/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 洛斯皮诺斯河五分钟输沙量

181对五分钟时段上，修正后的平均绝对对数误差为0.397，沿用上次值为0.481，ARX为0.426。

用早期洪水拟合，再比较九个后期测试日的相邻时段。 评测记录和研究代码在los_pinos/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://creativecommons.org/licenses/by/4.0/ · https://doi.org/10.1029/2024JF007761 · https://doi.org/10.1029/2025WR040371 · https://doi.org/10.5281/zenodo.13357002 · https://doi.org/10.5281/zenodo.18697740 · https://zenodo.org/records/13357002

## Figure · 图示

The dashed line marks exact agreement. The same observations appear in both panels.

两个面板使用相同测量值，虚线表示预测与实测相符。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。

## Rebuild from source data · 从源数据重跑

Run in a working copy of this case. The scripts write new tables in place. Install curl, NumPy, pandas, SciPy, scikit-learn. The fetch step verifies the two Zenodo archives and extracts just the Pinos and Eshtemoa data files from the authors’ code archive into `selected.zip`. The second run reads the original flood records in `hyd.zip`.

在本案例的工作副本中运行，脚本会重新生成同名表格。依赖为curl, NumPy, pandas, SciPy, scikit-learn。脚本校验两份Zenodo压缩包，从作者的代码包中仅提取Pinos和Eshtemoa两份数据，生成`selected.zip`。第二次运行读取`hyd.zip`中的原始洪水记录。

```sh
cd los_pinos
python3 -B fetch.py
python3 -B benchmark.py
python3 -B raw.py
cd ..
python3 -B check.py
```
