# Penetration resistance at the Huygens landing site

![Penetration resistance at the Huygens landing site](figure.png)

Huygens landed on Titan on 14 January 2005. During one part of the impact, resistance fell by **5.59 N per centimetre** overall. The steepest 8.74 mm rise ran from 33.12 to 41.86 mm, with a slope of **+1.40 N/mm**. Dropping its highest sample left a slope of +1.42 N/mm.

We converted ACC-E samples 71–157 to force using 2.054 N per count and fitted a straight line at every starting point for each span. The depth estimate uses first contact at sample 47, 10 kHz sampling and a constant speed of 4.60 m/s. This places the 87 readings between 11.04 and 50.60 mm. The resulting lengths describe trends in one impact record.

Every slope was negative for spans of 17.48 mm or more. The threshold held after a three- or five-point median filter or trimming ten samples from both ends. Allowing each reading to shift by half a count in the direction most favorable to a rise moved the threshold to 22.54 mm.

Could the electronics sustain the elevated readings after the local peak? We used the average of samples 120–127 as the constant input, initialized the second-order filter's free response at 128–129 and predicted samples 132–138. The measured mean was **55.16 N**, compared with **45.96 N** from the filter model. Omitting samples 128–131 left the local slope at +1.50 N/mm.

[Calibrated profile](profile.csv) · [Window scan](windows.csv) · [Masked reconstruction errors](predictions.csv)

## Figure / 图注

Orange marks the steepest 8.74 mm rise. The right panels compare the post-peak signal with free filter ringing and show the strongest slope at each window size.

橙色标出跨度8.74毫米时上升最快的一段。右上对照峰值后的实测读数与电路自由余振，右下展示每个窗口跨度下的最大斜率。

## Offline verification

Run in this directory with the Python 3.11+ standard library. The script checks calibration, every window, the rounding and deletion tests, and the filter prediction.

```sh
python3 -B check.py
```

## 惠更斯号在土卫六着陆时的贯入阻力

2005年1月14日，惠更斯号在土卫六着陆。在本次分析的贯入段里，阻力平均每深入一厘米下降**5.59牛**。取跨度为8.74毫米的窗口，上升最快的一段位于33.12至41.86毫米，斜率为**每毫米+1.40牛**。删去最高点后仍为每毫米+1.42牛。

按每格2.054牛换算ACC-E探针第71至157点的读数，对每种跨度的每个起点分别拟合直线。以第47点首次接触地面、采样率10千赫和匀速4.60米/秒估算深度，87个读数覆盖11.04至50.60毫米。这些长度描述本次撞击记录中的趋势变化。

从17.48毫米起，每个窗口的斜率都为负。改用三点、五点中值滤波或从首尾各裁掉十点，阈值保持一致。允许每个读数朝最有利于上升的方向偏移半格后，阈值移至22.54毫米。

尖峰过去后，电路余振能否解释持续偏高的读数？取第120至127点均值为恒定背景，用第128、129点确定二阶滤波器自由余振的初始状态，外推第132至138点。实测均值为**55.16牛**，电路模型预测**45.96牛**。去掉第128至131点后，局部斜率仍有每毫米+1.50牛。

在本目录运行 `python3 -B check.py`，仅需Python 3.11以上版本和标准库。脚本核对标定、各跨度的全部窗口、取整和删点检验，以及电路模型预测。

## Rebuild / 重现实验

Run on a working copy with NumPy and Matplotlib. The supplied profile includes two extra samples on each side for median filtering. The optional first command regenerates it from the linked PDS table and verifies its SHA-256 digest. The second command also masks blocks of 4, 8 or 12 readings with a two-sample buffer on each side, then scores five reconstruction methods on the held-out blocks.

在副本中使用NumPy和Matplotlib。随附的校准表在首尾各多保留两点供中值滤波使用。第一条命令可选，可从下方PDS原始表重新生成校准表并校验SHA-256。第二条命令还会轮流遮住4、8或12点，两侧各留出两点，比较五种方法对遮挡部分的重建误差。

```sh
python3 -B extract.py SSP_ACCE_057_1_R_IMPACT.TAB
python3 -B titan.py
python3 -B plot.py
```

## Sources / 来源

- [Huygens Surface Science Package, Open University team via NASA PDS](https://pds.nasa.gov/ds-view/pds/viewProfile.jsp?dsid=HP-SSA-SSP-3%2F4-DESCENT-V1.0)
- [ACC-E impact data, column 5](https://atmos.nmsu.edu/pdsd/archive/data/hp-ssa-ssp-3-4-descent-v10/hpssp_0001/DATA/DESCENT/RAW/ACCE/SSP_ACCE_057_1_R_IMPACT.TAB)
- [Flight calibration](https://atmos.nmsu.edu/pdsd/archive/data/hp-ssa-ssp-3-4-descent-v10/hpssp_0001/CALIB/SSP_CAL.ASC)
- [Instrument response, equation 2, pp. 8–9](https://atmos.nmsu.edu/pdsd/archive/data/hp-ssa-ssp-3-4-descent-v10/hpssp_0001/DOCUMENT/ACC_RESPONSE.PDF)
- [Atkinson et al., section 2, impact velocity](https://oro.open.ac.uk/22497/1/2010_Atkinson_et_al_final_preprint.pdf)
