# A one-step change to a 16-element antenna array

![A one-step change to a 16-element antenna array](figure.png)

Lowering element 7 from level 7 to 6 reduced the nominal peak from **−27.42 to −27.80 dB**, narrowed the beam and increased directivity. The changed mirror pair averages 6.5, halfway between two available levels. All 16 elements remain active.

The model uses independent, isotropic, in-phase elements with half-wavelength spacing, equal total power and integer amplitudes 0–7. The peak is the strongest response at or beyond the sector edge on either side of broadside, reported relative to broadside. At each edge the mirror design minimizes this peak over all symmetric choices. The asymmetric design minimizes it among all choices with at least the mirror design's directivity.

| Sector edge / 保护半角 | Weights / 档位 | Peak / 峰值 (dB) | Directivity / 方向性 (dBi) | Half-power width / 半功率全宽 |
| --- | --- | ---: | ---: | ---: |
| 10.369°–10.409° | `2234567777654322` | −27.4191 | 11.3033 | 8.1223° |
| | `2234566777654322` | −27.7997 | 11.3314 | 8.0696° |
| 16.423°–16.686° | `1234567777654321` | −31.9528 | 11.1270 | 8.5098° |
| | `1234566766654321` | −32.1069 | 11.2195 | 8.3289° |

Both intervals were selected after scanning. With θ measured from broadside, the exact intervals in X = cos(π sin θ / 2) are [0.96, 0.9603] and [0.90, 0.903]. The search groups mirror pairs by sums and differences. Rational Bernstein bounds compare the selected designs at both endpoints and eliminate rivals on the smaller evaluation region. Broadside directivity is (Σw)² / Σw².

In 512 paired trials, each channel had independent Gaussian errors with standard deviations of 2% amplitude and 2° phase. Both designs in a pair received the same errors. At X = 0.96, the one-step change lowered the peak in 327 trials and by 0.277 dB on average. At X = 0.90 the second design lowered it in 262 trials, with a **0.081 dB mean increase**. These are simulation results on 2,049 direction-cosine samples per side, with an 8,193-point check every 16th trial.

[Nominal metrics](nominal.csv) · [Reduced design sets](survivors.csv) · [Paired trials](paired.csv)

## Figure / 图注

Each row compares a mirror design with an asymmetric one. The histograms show the change in peak response under channel errors. Green bars indicate a lower peak.

每行对比一组镜像和非对称配权。右侧直方图展示加入通道误差后的峰值变化，绿色表示非对称方案峰值更低。

## Offline verification

Run in this directory with the Python 3.11+ standard library. This checks the saved candidates, both interval certificates, half-power widths and trial statistics. It also checks the peak versus directivity trade-off at X = 0.93, where the unrestricted design can switch off an element.

```sh
python3 -B check.py
```

## 只调一档的16阵元天线设计

把第7路从7调至6，理想模型中的峰值从**−27.42降至−27.80 dB**，主瓣变窄，方向性提高。这对镜像阵元的平均幅度变成了6.5，恰好处在两个整数档之间。16路全部保持开启。

模型使用半波距、独立各向同性、同相的阵元，按等总功率比较，幅度取整数0至7。以正前方响应为基准，在两侧保护半角及以外寻找最大响应。表中每组第一行是所有镜像配置中峰值最低的方案。第二行允许非对称配权，在方向性至少达到第一行水平的全部配置中，峰值达到最小。

两个区间从扫描结果中选出。以θ表示相对正前方的角度，令X = cos(π sin θ / 2)，精确区间分别为[0.96, 0.9603]和[0.90, 0.903]。搜索按镜像对的和与差分组，用有理数Bernstein包络核对入选方案的两个端点，并在较小的评测区域排除竞争者。正向方向性为(Σw)² / Σw²。

512次配对仿真采用各通道独立的高斯误差，幅度标准差2%，相位标准差2°，每组两种方案共用同一组扰动。X为0.96时，单路下调一档的方案有327次峰值更低，平均下降0.277 dB。X为0.90时，第二组非对称方案有262次峰值更低，平均**上升0.081 dB**。每侧使用2,049个方向余弦网格点，每16次用8,193点加密复核。

在本目录运行 `python3 -B check.py`，只需Python 3.11以上版本及标准库。脚本核对留存候选、两个区间的最优性、半功率宽度及扰动统计，并复算X为0.93时峰值与方向性的权衡。该角域下的自由设计允许关闭一路。

## Rebuild / 重现实验

Use a working copy. Full enumeration requires a C++17 compiler available as `c++`. Paired trials use NumPy with seed 20270101. Plotting also uses Matplotlib. The calculation uses ideal channels with independent errors.

建议在副本中执行。完整枚举需要能用 `c++` 调用的C++17编译器。扰动仿真使用NumPy和随机种子20270101。制图另需Matplotlib。仿真以理想阵元和独立通道误差为条件。

```sh
python3 -B enumerate_designs.py
python3 -B paired.py
python3 -B check.py
python3 -B plot.py
```

## Related work / 相关研究

- [Quantized excitations and element positions in array synthesis](https://zhangxuejing7.github.io/HomePage/data/DSParrayGeo.pdf)
- [Dolph, continuous array weights](https://doi.org/10.1109/JRPROC.1946.225956)
