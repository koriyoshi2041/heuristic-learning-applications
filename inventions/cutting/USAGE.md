# Keeping a usable panel after cutting

![Keeping a usable panel after cutting](figure.png)

On SawNest B01 the largest intact offcut grew 43.9% and cuts fell from 12 to 10 on one sheet. Adding an 18 × 30 inch door in a separate test reduced the order from two sheets to one.

At the standard 1/8 inch kerf, the B01 offcut grows from 424.69 to 611.08 square inches. The optimizer keeps the minimum sheet count and searches guillotine cuts for the largest contiguous rectangle. The check reconstructs each cut and the comparison layout for six orders and three kerfs. The threshold test asks whether another 1/1024 square inch would fit. Of 149 additional door variants, 10 save a sheet and 139 tie. The job descriptions in `jobs.json` adapt SawNest data under CC BY 4.0. We converted units and fields, added door jobs and generated new layouts. B02 is a separate exact-fit control.

[demo.html](demo.html) · [jobs.json](jobs.json) · [verify/limits.csv](verify/limits.csv) · [doors.csv](doors.csv)

## Figure / 图注

Both layouts cut seven parts from one sheet. The revised offcut can accommodate an 18 × 30 in door, outlined with dashes.

两套排样都从一张板切出七件。改排后的整块余料能容纳虚线标出的18×30英寸门板。

Rebuild the figure / 重新绘图　`python3 -B plot.py` (NumPy, Matplotlib)

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 切完橱柜还能留出一扇门

SawNest B01同用一张板，最大矩形余料面积增加43.9%，切割从12刀减到10刀。另加一扇18×30英寸门板的扩展题从两张降到一张。

标准锯缝1/8英寸下，B01的最大整块余料由424.69增至611.08平方英寸。先固定最少板数，再在贯穿直切方案里搜最大的完整矩形。程序核对六单、三档锯缝的逐刀方案和对照布局，独立上界程序再检查多出1/1024平方英寸是否可行。另测149种门板订单，10种省一张，139种持平。jobs.json按CC BY 4.0改编SawNest数据，转换单位和字段，另加门板并生成新排法。B02单列为尺寸恰好吻合的对照。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　Node.js for the final two commands / 最后两条命令需Node.js

```sh
python3 -B verify/exact.py
python3 -B verify/replay.py
python3 -B verify/threshold.py
node solve.cjs
python3 -B verify/check_js.py
```

## Sources and inputs / 数据与来源

- [SawNest · benchmarks and original layouts](https://sawnest.com/benchmarks)
- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
