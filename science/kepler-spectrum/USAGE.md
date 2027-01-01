# Periodic dimming and the Kepler spectrum

![Periodic dimming and the Kepler spectrum](figure.png)

A Fourier random forest placed all five positives in the top seven of 570 curves. Replacing the 12-sample band and harmonics lowered average precision from 0.9429 to 0.2833.

The training split contains 5,087 curves. A recurrent dimming rule scored 0.2399, rising to 0.4104 with a brightening control. The subsequent harmonic analysis uses the same test set. Shifting the intervention by 40 frequency bins left or right yielded 0.9250 and 0.9429. A six-band rule scored 0.8583. These are catalog-label predictions on an anonymous dataset.

**Figure 1.** The same forest is scored after each intervention. The shifted bands control for editing the spectrum. Rebuild with `python3 -B plot.py` using NumPy and Matplotlib.

## Reproduce the comparison

Run in this folder with Python 3.10 or later. The check uses the standard library and works offline.

```sh
python3 -B check.py
```

The offline check reads the included evaluation tables and recalculates the scores. The original analysis code in `method/` documents the implementation. Full training or simulation is a separate step and requires the upstream inputs and scientific packages imported by those scripts.

### Rebuild from source

Place the Kaggle archive in `method/` as `kepler.zip`. Install NumPy, pandas, SciPy, scikit-learn and XGBoost. Each row must have 3,197 measurements.

```sh
cd method
echo 'e72e0860bc81b7ff0dd9f644412c6d9a3b3931f211ec0370d4265babc2825ca3  kepler.zip' | shasum -a 256 -c -
for script in kepler_data transits kepler_dev kepler spectral kepler_check harmonics
do
  python3 -B "$script.py" || exit 1
done
```

[Source and benchmark](https://www.kaggle.com/datasets/keplersmachines/kepler-labelled-time-series-data)

## 开普勒周期性变暗与频谱信号

570条曲线中，频谱随机森林将5个正例都排进前7。替换12个采样点对应的频带与谐波后，平均精度从0.9429降至0.2833。

训练集含5,087条曲线。重复变暗规则得分0.2399，加入变亮对照后升至0.4104。后续频带分析沿用同一测试集。将替换位置左移或右移40格分别得到0.9250和0.9429。六频带规则为0.8583。预测目标是匿名数据集中的目录标签。

**图 1.** 每次替换后都用同一森林计分，平移频带用来对照修改频谱本身的影响。安装NumPy和Matplotlib后运行`python3 -B plot.py`可重绘。

### 复算

在本目录运行`python3 -B check.py`，使用Python 3.10及以上版本的标准库即可。离线核验读取随附评测表，重新计算分数。原实验代码见`method/`。从头训练或仿真还需要上游输入和源码引用的科学计算包。

### 从原始输入重跑

下载Kaggle原始压缩包，保存为`method/kepler.zip`。安装NumPy、pandas、SciPy、scikit-learn和XGBoost。每行含3,197个测量值。

```sh
cd method
echo 'e72e0860bc81b7ff0dd9f644412c6d9a3b3931f211ec0370d4265babc2825ca3  kepler.zip' | shasum -a 256 -c -
for script in kepler_data transits kepler_dev kepler spectral kepler_check harmonics
do
  python3 -B "$script.py" || exit 1
done
```

[原始资料与基准](https://www.kaggle.com/datasets/keplersmachines/kepler-labelled-time-series-data)
