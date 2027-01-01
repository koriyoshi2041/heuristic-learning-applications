# A two-cam pen plotter

![A two-cam pen plotter](figure.png)

Across 26 letters, mean pen-down RMS error fell from 127.91 to 3.34 µm with smoothed cams, and to 0.51 µm with sharp profiles.

Two disk cams drive a pen in X and Y. The baseline subtracts a 4 mm roller radius at every position. The new contours exclude the full area swept by the roller and slow the pen near corners. Sharp corners demand higher accelerations. The check verifies the main averages from eight combinations from `isolate.csv`, with 5,760 simulation phases per letter. A second test aligns 25 continuous strokes by arc length. It excludes E, which needs a pen lift. The numerical targets and reference linkage parameters in `sources/reference.npz` come from the public LInK demo. Open `studio.html` to draw a new path.

[studio.html](studio.html) · [plates/B.svg](plates/B.svg) · [isolate.csv](isolate.csv) · [sources/replay.csv](sources/replay.csv)

## Figure / 图注

Two cam profiles trace a 40 mm B. The logarithmic plot compares mean pen-down RMS error across all 26 letters.

两片凸轮写出40毫米高的B。右图用对数坐标比较26个字母的平均落笔均方根误差。

Rebuild the figure / 重新绘图　`python3 -B plot.py` (NumPy, SciPy, Matplotlib)

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 让两片凸轮记住笔迹

在26个字母上，落笔时的平均均方根误差从127.91微米降至3.34微米。保留尖角时降至0.51微米。

两片盘分别控制笔尖的横纵位置。基础版在每处直接减去4毫米滚轮半径，改进版扣除滚轮扫过的整个区域，并在拐角放慢笔速。保留尖角会增大加速度。核对程序从isolate.csv复算八种组合，每字模拟5,760个相位。另一组按弧长配准的比较覆盖25个连续字母，需要抬笔的E单列。sources/reference.npz保存了从LInK公开演示提取的目标轨迹和连杆数值。打开studio.html可以手绘新轨迹。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　NumPy, SciPy

```sh
python3 -B machine.py
python3 -B isolate.py
python3 -B sources/replay.py
python3 -B unseen.py
```

## Sources and inputs / 数据与来源

- [LInK Alphabet Demo · Heyrani Nobari et al.](https://huggingface.co/spaces/ahn1376/LInKAlphabetDemo/tree/main)
- [LInK · paper](https://openreview.net/pdf?id=a1MRjOL6WJ)
- [Roller follower geometry](https://www.cs.cmu.edu/~rapidproto/mechanisms/chpt6.html)
