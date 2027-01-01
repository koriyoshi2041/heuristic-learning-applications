# Refitting the LInK alphabet

![Refitting the LInK alphabet](figure.png)

Keeping the LInK demo topology for each letter, mean ordered distance fell 95.56% and Chamfer distance fell 57.56% across the alphabet.

The optimizer moves pivots and adjusts lengths and writing intervals. The check compares both designs under the same LInK scoring protocol using the main K. Ordered distance improved on 25 letters and tied on T. The separate 40 mm test excludes E because it needs a pen lift. A compact alternative for K reduces RMS error from 3.56 to 0.32 mm while shortening the longest bar from 478 to 441 mm. The reference archive holds numerical demo parameters and targets. The solver uses signed circle intersections. Full-turn certificates cover the ideal planar mechanism.

[demo.html](demo.html) · [figure/result.png](figure/result.png) · [score/scores.csv](score/scores.csv) · [dense.csv](dense.csv) · [audit/demo.html](audit/demo.html)

## Figure / 图注

The compact K and the full-alphabet test use different refits. The right panel compares ordered distance on a logarithmic scale.

左图展示紧凑版K，右图用主版K参与26字母测试，按对数坐标比较有序距离。

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 重配26副纯连杆写字机构

保留LInK演示的26副连杆连接关系，重新拟合后，平均有序距离下降95.56%，平均Chamfer距离下降57.56%。

优化器调整固定点、杆长与落笔区间。主版K参与全套LInK同口径评分，25字有序距离降低，T持平。另按40毫米字样测量连续笔迹，需抬笔的E单列。紧凑版K把均方根误差从3.56降至0.32毫米，最长杆从478缩至441毫米。输入包提取公开演示的数值参数和字样，求解器用有向圆交点计算。整圈证书核验理想平面机构的连续运动。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　NumPy, SciPy, C++17

```sh
python3 -B score/check.py
python3 -B score/evaluate.py novel.npz
python3 -B remeasure.py
python3 -B audit/certify.py novel
```

For a fresh optimization, run these scripts in order. The C++ helper is compiled on demand.

完整重新拟合可按以下顺序执行，脚本会编译C++辅助程序。

```sh
for step in original combine hardest push polish select_best smaller tiny save_compact
do
    python3 -B "$step.py" || exit 1
done
```

## Sources and inputs / 数据与来源

- [LInK Alphabet Demo · Heyrani Nobari et al.](https://huggingface.co/spaces/ahn1376/LInKAlphabetDemo/tree/main)
- [LInK · paper](https://openreview.net/pdf?id=a1MRjOL6WJ)
- [LInK · scoring protocol](https://github.com/ahnobari/LInK/blob/caff27e92fd3fda8e5176ea07af8e880d6e53304/Test.py)
