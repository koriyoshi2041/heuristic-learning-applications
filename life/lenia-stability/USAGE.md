# Stabilizing a Lenia memory ring

![Stabilizing a Lenia memory ring](figure.png)

**Figure 1.** A gain below one means the perturbation shrank. The measured gain follows the prediction on both sides of the certified threshold.

The stability threshold lies between 0.00919011758237 and 0.00919011758238 in self-weight. At 1%, the certified local contraction factor is at most 0.9933657.

Mix the normalized kernel with the identity at weight d. For this finite-grid equilibrium, 52 cells are full and eight are interior. After the first update of a state within 0.0001 in sup norm, contraction holds in the eight-cell Euclidean ball of radius 0.004 at d = 0.01. The rational certificate checks the inequalities directly. Run python3 replicate.py with NumPy for separate floating-point perturbations.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `hold.csv`, `other_rings.csv`, `repeat.csv`, `ring_states.json`, `spec.json`, `sweep.csv`, `writes.csv`.

[Research background / reference implementation](https://arxiv.org/abs/1812.05433)

## 让Lenia记忆环稳定下来

**图1。** 放大倍数小于1表示扰动衰减。阈值两侧的实测变化与理论预测吻合。

自权重稳定阈值在0.00919011758237与0.00919011758238之间。自权重1%时，局部收缩因子上界为0.9933657。

把归一化卷积核与权重为d的恒等核混合。这个有限格点平衡态有52个满格和8个中间值格。初始最大误差至多0.0001时，第一次更新后落入8维半径0.004的欧氏球，d为0.01时在球内收缩。证书用有理数直接校验不等式。另可用NumPy运行python3 replicate.py观察浮点扰动。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`hold.csv`, `other_rings.csv`, `repeat.csv`, `ring_states.json`, `spec.json`, `sweep.csv`, `writes.csv`。

[研究背景与参考实现](https://arxiv.org/abs/1812.05433)
