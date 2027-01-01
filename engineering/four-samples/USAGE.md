# Where to take four sediment samples

![Where to take four sediment samples](figure.png)

With four samples, stratification beat random placement in 42 of 54 groups, lowering mean absolute log error by 0.02339.

Keep the sample budget fixed. Average sites within each group before comparing the two designs. The evaluation records and research code are in river/. Rebuilding upstream inputs may require the source data and scientific Python packages.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 四次测沙该挑什么水情

四个采样点按流量分层后，54组中42组优于随机采样，平均绝对对数误差下降0.02339。

固定采样预算，先在每组内对站点求平均，再比较两种设计。 评测记录和研究代码在river/，从上游重新准备输入时按需取得原始数据并安装科学计算依赖。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://esurf.copernicus.org/articles/11/681/2023/ · https://doi.org/10.5281/zenodo.7641313

## Figure · 图示

Each bar represents one group. Positive bars favor flow stratification.

每根柱代表一组，正值表示按流量分层更准。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。

## Source table · 原始表

[Hosseiny et al., Zenodo 7641313](https://doi.org/10.5281/zenodo.7641313) supply the measurements under the [GNU GPL version 2 or later](river/GPL-2.0.txt). On 1 January 2027 we included the first 11 columns of the workbook’s first sheet as [river.csv](river/river.csv), converted to CSV with shorter field names. From `river/`, run `python3 data.py` with curl, openpyxl, pandas and NumPy to retrieve the workbook, check its digest and regenerate the tables.

[Hosseiny等人的Zenodo数据集](https://doi.org/10.5281/zenodo.7641313)按[GNU GPL第2版或更高版本](river/GPL-2.0.txt)提供观测数据。2027年1月1日，我们将首张工作表的前11列转存为[river.csv](river/river.csv)，并缩写列名。安装curl、openpyxl、pandas和NumPy后，进入`river/`运行`python3 data.py`，即可下载、校验原表并重新生成数据。
