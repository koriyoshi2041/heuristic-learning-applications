# Two complete output cycles in Conway’s Life

![Two complete output cycles in Conway’s Life](figure.png)

**Figure 1.** The two four-bit values return to (0, 1) at updates 24 and 48. Dashed lines show the output period.

Fifty confirmed updates span two 24-state cycles plus two transitions over a run of 574,619,648 generations.

The program packs two 4-bit registers into one output byte on Nicolas Loizeau’s 8-bit circuit. Three consecutive samples confirm each pair. The period describes the output, while the entire cell population varies. The linked original layout and assembler are required to replay the field.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `fibpairs.asm`, `fibpairs_port_cells.csv`, `fibpairs_samples.csv`, `fibpairs_states.csv`.

[Research background / reference implementation](https://github.com/nicolasloizeau/scalable-gol-computer/tree/27d51b386593075d329a27baad5e67ef1488e588)

## 生命游戏中的两圈斐波那契

**图1。** 两只四位寄存器在第24次与第48次更新回到(0,1)。虚线标出输出周期。

一次连续运行574,619,648代，确认50次数对更新，覆盖两个24态周期并多走两步。

在Nicolas Loizeau八位电路上，一字节打包两个四位寄存器，连续三个采样一致才确认。周期指输出数对，整个场中的细胞数仍在变化。重新运行格场需要上方原始电路与汇编器。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`fibpairs.asm`, `fibpairs_port_cells.csv`, `fibpairs_samples.csv`, `fibpairs_states.csv`。

[研究背景与参考实现](https://github.com/nicolasloizeau/scalable-gol-computer/tree/27d51b386593075d329a27baad5e67ef1488e588)
