# A conditional carry pass for Difference Engine No. 2

![A conditional carry pass for Difference Engine No. 2](figure.png)

On 10,000 rows of the manual’s polynomial, the simulated shared carry shaft needed 21,703 revolutions instead of 40,000, saving 45.74%.

The C15 arm can warn C16 after its visit. Test that latch once after the first pass in each even or odd group. A second sweep is needed in 1,703 of 20,000 groups. At row 144 a single sweep misses exactly 10¹⁶. The check rebuilds all rows using the decimal condition on the lower 15 digits and digit 16. The count measures a proposed independently driven carry shaft. The museum machine also has a fixed mainshaft sequence for locking, restoration and printing.

[demo.html](demo.html) · [shared.csv](shared.csv) · [table.csv](table.csv) · [experiments.csv](experiments.csv)

## Figure / 图注

The second pass resolves a late carry at row 144. Polling C16 reduces cumulative turns on the separate carry drive.

第144行的延迟进位由第二圈补齐。检查C16后，独立进位轴的累计转数减少。

Rebuild the figure / 重新绘图　`python3 -B plot.py` (NumPy, Matplotlib)

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 巴贝奇差分机何时需要第二圈进位

在手册多项式的10,000行模拟中，共用进位轴从40,000转降到21,703转，减少45.74%。

C15可能在C16扫过后才触发它。奇、偶每组第一圈结束时各检查一次C16，20,000组中有1,703组需要再转一圈。第144行若只转一圈会恰好少10¹⁶。程序根据低15位与第16位的十进制条件逐行重建。这里统计设想中可独立驱动的进位轴，博物馆实机主轴另有锁定、还原与打印时序。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　Python standard library / Python标准库

```sh
python3 -B carry.py
```

## Sources and inputs / 数据与来源

- [Science Museum · Difference Engine No. 2 technical description](https://www.sciencemuseum.org.uk/sites/default/files/2023-09/DE2_Technical_Description.pdf)
- [Science Museum · user manual](https://www.sciencemuseum.org.uk/sites/default/files/2023-08/User_Manual_PDF_Vsn_1.1_Final_SEC1.pdf)
