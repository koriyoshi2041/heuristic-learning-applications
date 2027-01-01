# Recover a weak pulse from eight moments

![Recover a weak pulse from eight moments](figure.png)

Across 17,898 candidates the six-model vote improved F1 from 0.88372 to 0.89553, with 17 more true detections and 21 fewer false positives.

Both arms use the same eight columns and held-out rows. The comparator is the local replay of the author program, not the value printed for another evaluation. See model/eight/match_mom.py for training with htru.zip, NumPy, SciPy, pandas, scikit-learn and XGBoost. Each row is tested once.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 用八列统计量找回弱脉冲

在17,898条候选上，六模型组合的F1从0.88372升到0.89553，多识别17个真脉冲星，少报21个干扰源。

两组使用相同八列和相同留出行，每行仅测一次。对照为作者程序的本地复跑结果。训练入口为model/eight/match_mom.py，需要htru.zip和所列科学计算包。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://archive.ics.uci.edu/dataset/372/htru2 · https://doi.org/10.6084/m9.figshare.1536472.v1 · https://doi.org/10.1093/mnras/stac086

## Figure · 图示

Errors on the same 17,898 rows using only the eight HTRU2 inputs.

两组使用完全相同的17,898行记录和八个输入，分别比较误报和漏报。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
