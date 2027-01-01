# Four passes through a serial Lenia adder

![Four passes through a serial Lenia adder](figure.png)

**Figure 1.** Every column corresponds to a bit, starting with the least significant. A teal cell indicates a detected signal. Both runs generate a carry on the first pass. Clearing its return changes the next three sum bits.

All 995,328 detector readings matched the predicted logic across 41,472 configurations. With inputs 15 and 1, passing the carry back gives 16. Clearing it after the first pass gives 14.

The same four collision sites are reused on all four passes. Two four-bit operands, an initial carry and four independent control settings give 16 × 16 × 2 × 81 configurations. Each control can pass, clear or set the returning carry. The initial field supplies all operands, controls and replacement gliders.

Run the offline Python 3 check in this directory. It decodes six detector bits per pass from ports.json and checks the recorded mass range in serial-summary.json.

```sh
python3 -B check.py
```

For a field simulation, install NumPy and a C++17 compiler. The default replays both settings shown. Adding --all recomputes the full grid and replaces the two result files.

```sh
c++ -std=c++17 -O3 -ffp-contract=off batch.cpp -o batch
python3 -B replay.py
```

[Orbium background](https://arxiv.org/abs/2609.01348)

## 同一台串行加法器，四圈进位

**图1。** 从最低位开始，每列对应一位。青色格表示检测到信号。两次实验第一拍都产生进位。清除第一次回传后，接下来的三个和位都发生变化。

41,472种配置下，995,328次读口均符合逻辑预期。输入15和1，保留进位读出16，清除第一次回传读出14。

四拍复用同一组碰撞位置。两个四位输入、一个初始进位、四个独立的三选一控制，共有16×16×2×81种配置。每个控制可以保留、清空或置高回传进位。初态中预先排好操作数、控制信号及补给图案。

在本目录运行Python 3标准库复核。从ports.json逐拍解码六个读口，并核对serial-summary.json中的质量范围。

```sh
python3 -B check.py
```

安装NumPy和C++17编译器后，可按下列命令重演图中两组格场。追加--all会重跑全部配置并覆盖两份结果文件。

```sh
c++ -std=c++17 -O3 -ffp-contract=off batch.cpp -o batch
python3 -B replay.py
```

[Orbium研究背景](https://arxiv.org/abs/2609.01348)
