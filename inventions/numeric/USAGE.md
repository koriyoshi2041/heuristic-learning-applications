# Ten operations for 2ˣ

![Ten operations for 2ˣ](figure.png)

Refitting five AutoNumerics-Zero constants reduced the worst relative error on (0, 1] from 3.5200 × 10⁻¹⁵ to 2.1918 × 10⁻¹⁵ in real arithmetic, a 37.73% drop.

The fit balances six alternating error extrema. Both sides use the same interval proof, starting from the printed decimal constants for the baseline. The checker verifies rational certificates for 7–10 operations, extending the origin by the right limit. The binary64 test on an Apple M4 uses 1,092,754 inputs. With rounding at every operation, the sampled peak relative error fell 24.1% while peak absolute error rose 14.9%. The floating-point sample and the continuous real-arithmetic bound answer different questions.

[demo.html](demo.html) · [errors.png](errors.png) · [programs.json](programs.json) · [cert/bounds.csv](cert/bounds.csv) · [machine/summary.csv](machine/summary.csv)

## Figure / 图注

The left panel compares real-arithmetic extrema. The right panel shows sampled relative-error peaks with binary64 rounding.

左图比较实数运算的误差极值，右图展示逐步双精度舍入后的样本最大相对误差。

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 十步四则运算估算2ˣ

沿用AutoNumerics-Zero的十步结构，重拟合五个常数，在(0,1]上的实数最坏相对误差从3.5200×10⁻¹⁵降至2.1918×10⁻¹⁵，降幅37.73%。

拟合使六处正负交替的误差等高。对照使用论文印刷的十进制常数，两侧采用相同的区间证明。核验程序检查7至10步的有理数证书，零点取右极限。Apple M4上的双精度试验覆盖1,092,754个输入，每步舍入后，样本最大相对误差下降24.1%，最大绝对误差增加14.9%。浮点样本与连续实数区间分列。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　NumPy, mpmath, Clang with C++17

```sh
python3 -B fit.py
python3 -B rounding.py
python3 -B cert/prove.py
python3 -B cert/check.py
python3 -B machine/check.py
```

## Sources and inputs / 数据与来源

- [Real et al. · AutoNumerics-Zero](https://proceedings.mlr.press/v306/real26a.html)
