# A fixed-focus cemented doublet

![A fixed-focus cemented doublet](figure.png)

Across 13 wavelengths and 10 field angles, RMS geometric spot radius fell from 6.243 to 4.804 µm at the original detector plane.

The reference is the Thorlabs AC254-100-A prescription. Both lenses use the same detector plane, nominal 100 mm focal length and 6.5 mm of glass. The rounded N-FK51A/N-KZFS11 prescription cuts the 1.3° radius from 5.31 to 2.67 µm. The catalog lens wins at 0.1° and uses less expensive glass with a closer thermal expansion match. The check pools squared radii from the fresh 445–685 nm grid. Glass dispersion coefficients were extracted from the SCHOTT 2017 catalog.

[demo.html](demo.html) · [lenses.json](lenses.json) · [fields.csv](fields.csv) · [material.csv](material.csv)

## Figure / 图注

Ray intercepts at 1.3° use equal scales. The curves compare RMS radii on the same detector at ten field angles.

左图按相同比例展示1.3°处的光线落点，右图比较同一探测面十个视场角上的均方根半径。

Rebuild the figure / 重新绘图　`python3 -B plot.py` (NumPy, SciPy, Matplotlib)

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 固定探测面的双胶合透镜

固定原探测面，在13个波长、10个视场角上，几何光斑均方根半径从6.243降至4.804微米。

以Thorlabs AC254-100-A为对照，保持探测面、标称100毫米焦距与6.5毫米总厚度。N-FK51A与N-KZFS11组合取整后，1.3°处光斑半径从5.31降至2.67微米。原镜在0.1°处更好，玻璃也更经济、热膨胀系数更接近。复算按445至685纳米新网格汇总半径平方。色散系数取自SCHOTT 2017材料库。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　NumPy, SciPy

```sh
python3 -B validate.py
python3 -B repair.py
```

## Sources and inputs / 数据与来源

- [Thorlabs · AC254-100-A](https://www.thorlabs.com/catalogpages/obsolete/2020/ESK50-A.pdf)
- [SCHOTT · optical glass data](https://refractiveindex.info/download/data/2017/schott_2017-01-20b.agf)
- [Montana State · lens design exercise](https://www.montana.edu/jshaw/documents/EELE582_S15_HW9_Achromat_StockLenses.pdf)
