# Time a merger in two detectors

![Time a merger in two detectors](figure.png)

A two-to-one amplitude cap raised correct thresholded localizations from 52 to 58 in 70 short O3 windows.

Both scores use the same joint template bank. A detection must pass its own calibrated threshold and fall within 100 ms of the catalogue time in a circularly shifted 32 s window. This is a short-window localization test. See core.py (pick) and trials.py. Source runs require GWOSC strain and template files, NumPy, SciPy, h5py and requests.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 用两站记录定位引力波并合时刻

在70个O3短窗里，把强站振幅限制到弱站两倍后，过阈值且定位正确的事件从52个增至58个。

模板库相同。两站的振幅合并前先抑制单站尖峰。32秒短窗经过循环平移，结果须达到各自预先校准的阈值，且与目录时间相差不到0.1秒。计分见core.py的pick和trials.py。原始波形与模板取自GWOSC。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://gwosc.org/ · https://doi.org/10.1103/PhysRevLett.116.061102

## Figure · 图示

Each point represents one O3 event window. Teal marks a score above threshold within 0.1 seconds of the event.

每个点对应一个O3事件窗口。青色表示分数超过阈值且定位误差在0.1秒以内。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
