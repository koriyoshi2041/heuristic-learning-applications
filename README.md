[**English**](README.md) · [简体中文](README.zh-CN.md)　 /　 [Experiments](EXPERIMENTS.md) · [Data](DATA.md) · [Sources](SOURCES.md)

# Heuristic learning in experiments

![A pelican dives above the mountains at sunset. Pixels from its red pencil turn into swimming creatures on a path around the Moon.](figures/pelican.png)

We use heuristics to design machines, build artificial life and predict natural phenomena. We also study how models learn new rules from examples. [Explore 128 experiments in six areas](EXPERIMENTS.md).

[A cellular computer](life/pulse-computer/USAGE.md) · [Ten-day wind](science/wind-history/USAGE.md) · [A lunar clock](inventions/moon/USAGE.md) · [Online bin packing](science/bin-packing/USAGE.md)

## Can two cams write a letter?

Two rotating cams can draw the letter B. One moves the pen sideways, the other moves it up and down. What shape should we cut into each disk?

[![The simulated letter B, its two cam profiles and the error across 26 letters](inventions/writer/figure.png)](inventions/writer/USAGE.md)

The roller that follows the cam has a radius of 4 mm. Subtracting 4 mm from every point on the target profile left a mean tracking error of 127.91 µm across 26 letters. The roller can touch the disk a little ahead of the point we intended. We traced the area it sweeps out and slowed the pen at corners. In simulation, the mean pen-down RMS error fell to **3.34 µm** with smooth cams.

[Inspect the writing mechanism](inventions/writer/USAGE.md) · [Try a different path after cloning](inventions/writer/studio.html)

## What changes if a carry never returns?

In a Lenia simulation, the same four collision sites add numbers one bit at a time. The carry travels back to the start for the next pass. We tried adding 15 and 1, then repeated the run while clearing just the first returning carry.

[![Four passes of the adder with the first carry passed or cleared](life/lenia-serial/figure.png)](life/lenia-serial/USAGE.md)

The answer changed from **16 to 14**. We tested 41,472 combinations of operands, starting carry and return controls. All 995,328 detector readings agreed with the predicted bits.

[Replay the serial adder](life/lenia-serial/USAGE.md) · [Trace the memory of a moving pattern](life/lenia-circulating-memory/USAGE.md)

## Explore the experiments

Each case starts with a concrete question. A forecast can use the previous weather run. A river model can keep track of material stored between floods. A program learner can collect useful operations from several equivalent solutions. The index pairs each result with its own figure, supporting records and Git commit.

| Area | Cases |
| --- | ---: |
| [Invention and design](EXPERIMENTS.md#invention-and-design) | 15 |
| [Artificial life](EXPERIMENTS.md#artificial-life) | 34 |
| [Scientific prediction](EXPERIMENTS.md#scientific-prediction) | 39 |
| [Engineering experiments](EXPERIMENTS.md#engineering-experiments) | 28 |
| [Planetary environments](EXPERIMENTS.md#planetary-environments) | 4 |
| [Learning from examples](EXPERIMENTS.md#learning-from-examples) | 8 |

## Run the checks

Use Python 3.10 or later at the repository root. The commands below sample one case per area, check the two examples above, and run the entire collection.

```sh
python3 -B verify.py --quick
python3 -B verify.py inventions/writer life/lenia-serial
python3 -B verify.py
```

Each command first verifies the file checksums. The per-case `check.py` scripts use the standard library to rescore the bundled records or replay an experiment. See [Data](DATA.md) and the individual `USAGE.md` files for the inputs and tools used in full simulations, training and plotting. Open the included HTML files in a local browser to try the interactive experiments.

[Earlier heuristic learning experiments](https://github.com/koriyoshi2041/heuristic-learning-experiments)
