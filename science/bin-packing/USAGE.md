# Online bin packing

![Online bin packing](figure.png)

On OR4 the rule used 8,172 bins versus 8,209 for FunSearch, winning 18 and tying 2. On 100 new streams it saved 137 bins.

Place each item immediately. In priority.py pass the item and an integer NumPy array of feasible free capacities including an empty bin, then take the first argmax. The rule scores how crowded the residual neighborhood would become. All four OR families are present, including the two where FunSearch saved one or two bins. U1000 uses fresh 1,000-item streams. Exact is a separate ablation.

From this directory, run `python3 -B check.py` with Python 3.10 or later. The check uses the bundled records and the standard library.

## 在线装箱

OR4上对FunSearch为8,172比8,209箱，18胜2平。100条新物品流共少用137箱。

每件立即放下。给priority.py的local输入当前物品和可用余量整数数组，保留空箱，取第一个最高分。规则估计放下后附近余量是否过于拥挤。保留OR四组，含FunSearch略胜的两组。U1000是新生成的千件流，Exact是消融。

进入本目录，用Python 3.10或更高版本运行`python3 -B check.py`。复算只用所附记录和标准库。

## Sources · 来源

https://doi.org/10.1038/s41586-023-06924-6 · https://people.brunel.ac.uk/~mastjjb/jeb/orlib/binpackinfo.html

## Figure · 图示

Positive values mean fewer bins on the same input. Horizontal blue lines show family means.

正值表示在同一输入下少用的箱数。蓝线表示各组平均值。

Run `python3 figure.py` with NumPy and Matplotlib to redraw the figure. 用NumPy和Matplotlib运行`python3 figure.py`即可重绘。
