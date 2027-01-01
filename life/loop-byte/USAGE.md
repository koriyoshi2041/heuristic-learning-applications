# Writing one byte along a lineage

![Writing one byte along a lineage](figure.png)

**Figure 1.** Teal means the reader failed to copy fully and decoded a one. A complete 150-cell match decodes a zero. Addresses run from the most significant bit down.

All 256 bytes survived along the lineage. A reader launched after writing decoded every one of the 2,048 byte-address pairs correctly.

External edits write one bit per generation. Generations 9–13 repeat the final bit. The late reader arrives at step 1,359 and its copy is tested at step 1,510. A complete copy reads zero. For simulation, place the Golly files [Langtons-Loops.rule](https://github.com/AlephAlpha/golly/blob/master/Rules/Langtons-Loops.rule) + [Langtons-Loops.rle](https://github.com/AlephAlpha/golly/blob/master/Patterns/Loops/Langtons-Loops.rle) in this directory. Install NumPy and run python3 prepare-lineages.py && cd 写入 && c++ -O3 -std=c++17 late.cpp -o late && ./late.

From this directory, run the offline check with Python 3.10+ (standard library). It recomputes the comparisons from saved observations. Full simulations are separate.

```sh
python3 -B check.py
```

Inputs and reference data include `写入/audit.json`, `写入/bytes.csv`, `写入/late.csv`.

[Research background / reference implementation](https://doi.org/10.1016/0167-2789(84)90256-2)

## 给复制中的兰顿环写入一个字节

**图1。** 青色表示读头复制受阻，读出1。150格完整匹配读出0。地址从最高位向下排列。

256种字节均沿谱系留存。全部写完再投放读头，2,048个字节与地址组合全部读对。

每代由外部写入一位。第9至13代继续传播末位。第1,359步投放读头，第1,510步核验复制，完整复制表示零。 重演时把Golly文件[Langtons-Loops.rule](https://github.com/AlephAlpha/golly/blob/master/Rules/Langtons-Loops.rule) + [Langtons-Loops.rle](https://github.com/AlephAlpha/golly/blob/master/Patterns/Loops/Langtons-Loops.rle)放入本目录，安装NumPy后按上方命令运行。

在本目录用Python 3.10以上版本运行下列命令。脚本仅用标准库，依据留存的观测数据重算比较结果。重新运行完整模拟的步骤单独说明。

```sh
python3 -B check.py
```

输入与复核数据见`写入/audit.json`, `写入/bytes.csv`, `写入/late.csv`。

[研究背景与参考实现](https://doi.org/10.1016/0167-2789(84)90256-2)
