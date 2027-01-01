# Fewer edge flips at the same optimal round count

![Fewer edge flips at the same optimal round count](figure.png)

Across all 52 CG:SHOP 2026 instances with at most 60 points, the solver matched the published optimal round counts. Individual flips fell from 15,526 to 11,739 against our first solutions.

The contest minimizes the sum of parallel rounds across input triangulations. Keeping all 438 path lengths fixed, we reduced individual operations by 24.39%. Two sample instances are excluded. The checker replays both versions with exact integer geometry against converted coordinates in `show.json`. On instance 78, the allocation audit examined 102 schedules. Three were feasible at 26 rounds, with minimum flip counts 263, 267 and 268. The SAT rerun below checks that secondary optimum. Bounds come from ETH Flippers and are used after solving.

[demo.html](demo.html) · [figure/result.png](figure/result.png) · [results.csv](results.csv) · [allocation/schedule.csv](allocation/schedule.csv)

## Figure / 图注

Instance 78 reaches the same 26-round total with 263 edge flips, down from 291 in the first solution.

第78题保持总计26轮，翻边操作从本地首解的291次降到263次。

## Offline verification

Run from this directory using Python 3.11+ and the standard library.

```sh
python3 -B check.py
```

## 保持最优轮数，少翻几条边

在CG:SHOP 2026全部52道不超过60点的正式题上，逐题达到公开最优轮数。相比本地首解，实际翻边总数从15,526降至11,739。

竞赛目标是各输入三角网的并行轮数之和。保持438条路径各自的轮数，实际操作减少24.39%。统计另列两道样题。核验程序从show.json读取转换后的坐标，用整数几何重放首解与改进解。第78题枚举102组分配，26轮下三组可行，各自最少翻边263、267和268次。下列SAT重算可复查这个次级目标。ETH Flippers的上下界用于求解后对照。

在本目录运行 `python3 -B check.py`。离线核对只需Python 3.11以上版本及标准库。

## Rebuild the experiment / 重现实验

Use a working copy. The following commands regenerate result files.  
下列命令会重新生成结果文件，建议在副本中运行。

**Additional tools / 额外依赖**　python-sat and six for the SAT rerun / SAT重算需python-sat和six

```sh
python3 -B check/verify.py
python3 -m pip install -r requirements.txt
python3 -B allocation/audit.py
python3 -B reproduce.py random_instance_78_40_10
```

## Sources and inputs / 数据与来源

- [CG:SHOP 2026 · problem and instances](https://cgshop.ibr.cs.tu-bs.de/competition/cg-shop-2026/)
- [ETH Flippers · bounds, pinned revision](https://github.com/Lbattini/ETH-flippers-CGSHOP2026/blob/a8aba724174dc915c94fe531c2ea3ab5913301cb/instancesStats.json)
- [ETH Flippers · Fig. 1](https://arxiv.org/pdf/2603.21293#page=1)
