# Asymmetric three-bit antenna weights

![Asymmetric three-bit antenna weights](figure.png)

Allowing asymmetric weights reduced peak response from −30.48 to −32.89 dB against the best mirror-symmetric design. Half-power beamwidth increased by 0.75°.

Use 16 in-phase, independent isotropic elements at half-wavelength spacing. Amplitudes are integers 0–7. The objective is the strongest response at least 13.864° from broadside, relative to broadside. The winning sequence is `0112345666654321`. The check sums complex fields, compares the certified intervals for the remaining candidates and counts 376 wins over the symmetric design in 512 perturbed trials. The C++ search and rational subdivision regenerate the global certificate.

[demo.html](demo.html) · [nominal.csv](nominal.csv) · [certificate.json](certificate.json) · [paired.csv](paired.csv)

## Figure / 图注

The asymmetric weights shift the peak outside 13.864° from −30.48 to −32.89 dB relative to broadside.

以正前方为基准，非对称配权将13.864°以外的峰值响应从−30.48降至−32.89 dB。

Rebuild the figure / 重新绘图　`python3 -B plot.py` (NumPy, Matplotlib)

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 非对称三位天线阵列

允许非对称配权后，峰值响应从最佳镜像设计的−30.48降至−32.89 dB，半功率主瓣宽度增加0.75°。

16个独立各向同性阵元同相，间距为半波长，幅度可取整数0至7。以正前方响应为基准，压低偏离正前方至少13.864°的最强响应。最优档位为0112345666654321。程序重算复数场、核对候选区间，并在512次扰动中复算出376次优于镜像设计。C++搜索与有理数细分可重建全局证书。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　C++17, NumPy, SciPy

```sh
python3 -B certify.py
python3 -B experiment.py
```

## Sources and inputs / 数据与来源

- [Dolph · continuous reference](https://doi.org/10.1109/JRPROC.1946.225956)
- [SciPy · Chebyshev window](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.windows.chebwin.html)
