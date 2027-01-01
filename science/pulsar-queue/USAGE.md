# Prioritize a pulsar review queue

![Prioritize a pulsar review queue](figure.png)

On 5,370 held-out candidates average precision increased from 0.93786 to 0.94144. Both top-268 queues contained 265 pulsars.

Sort the saved scores before evaluating the review budget. Tied scores enter together for average precision. The model directory records the feature and stacking stages. They require the HTRU2 source archive as htru.zip plus NumPy, pandas, SciPy, scikit-learn, XGBoost and LightGBM. The three pulsar studies reuse the same public catalogue.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 脉冲星复核队列

5,370条留出候选上，平均精确率从0.93786升到0.94144。两套排名的前268条都含265个真脉冲星。

把所附模型分数排序，再按固定复核名额统计真脉冲星。同分候选一起计入平均精确率。model目录保留特征构造和融合程序，训练另需htru.zip与科学计算环境。三项脉冲星实验共用一份星表。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://archive.ics.uci.edu/dataset/372/htru2 · https://doi.org/10.6084/m9.figshare.1536472.v1

## Figure · 图示

Cumulative detections in a queue of 5,370 candidates. Both methods find 265 pulsars in the first 268 positions.

在5,370个候选中按排序累计检出。两种方法都在前268个位置找回265颗脉冲星。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
