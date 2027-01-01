# Five filter panels in an ice-covered ocean

![Five filter panels in an ice-covered ocean](figure.png)

In an Enceladus model at 0.1 mm/s, a five-panel ring guaranteed at least 28.04 µm/s in the worst flow direction, above the 27.60 µm/s ceiling for regular six-panel rings.

Both rings divide the same total area equally among identical, one-sided apertures at one tilt and uniform azimuths. Flows range from vertical upwelling to horizontal. The five apertures face 18.79° below horizontal. At 10 cm² the guaranteed encounter flux is equivalent to 2.42 L/day, compared with 0.50 L/day for drifting. This geometric scenario assumes undisturbed flow.

The inputs in `earth.csv` are 51 complete Earth observations from Karakas et al., with speeds converted to mm/s. The denser control uses Ploug et al.’s 0.63 mm diameter and 732 m/day. Both datasets are credited below under CC BY 3.0. The checker verifies a drag balance after rescaling gravity to 0.12 m/s² and kinematic viscosity from 1.2 to 1.8 mm²/s. Jensen’s inequality and a grid correction bound the five-panel response. The comparison with drifting reverses between 22.5 and 24 µm/s of flow.

[earth.csv](earth.csv) · [settling.csv](settling.csv) · [results.csv](results.csv) · [transition.csv](transition.csv) · [transfer.csv](transfer.csv)

## Figure / 图注

Horizontal responses and sampled worst-case fluxes for equal-area filters. The angular bounds are evaluated separately.

比较等总面积滤扇的横向响应和采样所得最差通量。连续流向的上下界由核验脚本另算。

## Offline verification

Run in this directory with Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 冰下海洋中的五片滤扇

土卫二冰下海洋模型中，流速0.1毫米/秒时，五片滤扇在最不利来流下的等效速度至少为28.04微米/秒，高于规则六片方案的上限27.60微米/秒。

两组滤扇总面积相同，单面开口、等面积、同倾角，方位角均分。来流从竖直向上到水平。五片方案开口低于水平线18.79°。总面积10平方厘米时，最不利来流下的几何相遇量至少相当于每天2.42升水中的颗粒，随水漂浮为0.50升。模型假设滤扇不改变水流。

earth.csv从Karakas等的地球观测提取51行完整记录，沉速换算为毫米/秒。重颗粒对照采用Ploug等的平均粒径0.63毫米和沉速732米/天，两组数据按CC BY 3.0署名。程序把重力调至0.12米/秒²，运动黏度从1.2调至1.8平方毫米/秒，重算阻力平衡。利用Jensen不等式和流向网格误差核验五片下界。水流速度从22.5升至24微米/秒时，固着和漂浮的优势互换。

在本目录用Python 3.11或更新版本执行 `python3 -B check.py` 即可离线复核，仅需标准库。

## Rebuild / 重现实验

The following scripts regenerate tables in place. Use a working copy with NumPy, SciPy. Figure scripts also require Matplotlib.

下列程序会重写结果表。建议在副本中使用NumPy, SciPy重算，制图脚本另需Matplotlib。

```sh
python3 -B filters.py
python3 -B bounds.py
python3 -B transition.py
python3 -B sufficient.py
python3 -B transfer.py
python3 -B 03-Enceladus.py
```

## Sources / 来源

- [Karakas et al. (2009) · 51 complete records](https://doi.org/10.1594/PANGAEA.755949)
- [Ploug, Iversen and Fischer (2008) · dense-particle control](https://doi.org/10.1594/PANGAEA.761120)
- [CC BY 3.0 · PANGAEA data license](https://creativecommons.org/licenses/by/3.0/)
- [Choblet et al. · gravity model](https://doi.org/10.1038/s41550-017-0289-8)
- [Ocean circulation model](https://doi.org/10.3847/PSJ/acda95)
