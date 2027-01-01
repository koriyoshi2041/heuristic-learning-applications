**English** · [简体中文](README.zh-CN.md)　　[All 128 experiments](EXPERIMENTS.md) · [Run the checks](#run-the-checks) · [Data](DATA.md) · [Sources](SOURCES.md)

# 128 experiments in heuristic learning

![A pelican dives over the mountains at sunset, drawing an orbit around the Moon. Pixels from its pencil turn into swimming creatures.](figures/pelican.png)

An item arrives. You have to put it in a bin right away. How do you use as few bins as possible when you have no idea what comes next?

One rule we tried looks at how much space a placement would leave and how many other bins already have about that much room. Keeping a variety of gaps gives future items more ways to fit. On the 20 OR4 instances, this rule **beat DeepMind’s FunSearch 18 times and tied twice**.

We call a reusable rule like this a heuristic. These experiments explore how to find such rules, what they can do and which ones still work when the data or the environment change.

## From packing bins to reconstructing food webs

[![A. Online packing. B. Knot signatures. C. Human choices. D. Missing links in food webs.](figures/algorithms.png)](figures/algorithms.png)

- **A　[Online bin packing](science/bin-packing/USAGE.md)**　Our rule used 37 fewer bins than FunSearch (*Nature*) on OR4. We froze the rule and generated 100 more streams of 1,000 items each. It saved another 137 bins. FunSearch used two fewer bins on OR1 and one fewer on OR2.
- **B　[Knot signatures](science/knot-signatures/USAGE.md)**　We predicted knot signatures from geometry more accurately than DeepMind’s neural network (*Nature*) on its public split. On the PNAM test set, restricting the comparison to volumes absent from training and validation gave **91.09%** accuracy for our rule and 85.96% for PNAM8.
- **C　Human decisions**　Our specialists assigned probabilities to legal actions. On [apple picking](science/apple-choices/USAGE.md), [maze navigation](science/maze-habits/USAGE.md), [two-step decisions](science/two-stage-choices/USAGE.md) and [repeated games](science/repeated-games/USAGE.md), their log loss was lower than the full-vocabulary scores reported for Centaur-70B (*Nature*).
- **D　[Food webs](science/food-webs/USAGE.md)**　We hid feeding relationships in 29 food webs. Our first ten predictions recovered **6.50 links** on average, more than the hierarchical random graph (*Nature*), L3 (*Nature Communications*) and structural perturbation (*PNAS*).

For [mouse choices after a missed reward](science/mouse-choices/USAGE.md), our predictor outperformed two behavioral models we reconstructed from *Cell*. We also tested a strategy developed for the roster in a [reconstruction of Axelrod’s second prisoner’s dilemma tournament](science/tournament/USAGE.md). It ranked first in all 100 replays, ahead of the original winner, Tit for Tat.

## Forecasting wind and recovering planetary orbits

[![A. Global wind errors. B. Two exoplanet orbits. C. Aftershock locations. D. Double pendulum forecasts.](figures/science.png)](figures/science.png)

- **A　[Wind ten days ahead](science/wind-history/USAGE.md)**　Add one tenth of the average wind anomaly over the last two weeks to the seasonal average. On the WeatherBench 2 grid at 5.625°, global vector RMSE for 10 m wind was lower than GraphCast (*Science*) and Pangu-Weather (*Nature*) in both 2020 and 2022. Blue favors our rule and orange favors GraphCast.
- **B　[Planetary orbits](science/planet-periods/USAGE.md)**　Using only the first 37 and 160 radial velocity measurements, respectively, we recovered periods of **4.229 days** for 51 Pegasi b and **11.185 days** for Proxima b.
- **C　[Aftershocks](science/aftershock-maps/USAGE.md)**　On the 57 maps used to develop our rule, including relative position and depth raised pooled AUROC from 0.849 for the published network (*Nature*) to 0.872. On 37 additional maps, our rule outperformed an earlier tree model on 29.
- **D　[Double pendulum](science/double-pendulum/USAGE.md)**　We replaced a constant coefficient with one that varies with the angle between the rods. Predicting 0.25 seconds ahead, mean angular error fell from 30.88° to 2.52° on one measured trajectory and from 69.36° to 3.83° on the other.

[Blending other archived forecasts](science/wind-blend/USAGE.md) yielded lower ten-day wind error than the GenCast ensemble mean in 2020 and Aurora in 2022. We also improved [FGN wind forecasts](science/wind-cycles/USAGE.md) and [seasonal El Niño forecasts](science/enso/USAGE.md). Using the observation times of Alpha Centauri B, we recovered more [simulated planet signals](science/alpha-centauri/USAGE.md) than the harmonic model in the 2012 *Nature* paper. Other experiments include [pulsar screening](science/pulsar-eight/USAGE.md) and [gravitational wave event timing](science/gravitational-waves/USAGE.md).

### Other published methods we tested

| Question | Baseline our method outperformed in this comparison |
| --- | --- |
| [How do we separate clusters when their number is known?](science/cluster-cuts/USAGE.md) | Genie and an automatic peak selection variant of the density peaks algorithm from *Science* |
| [How fast do mammals from unseen groups metabolize energy?](science/metabolic-rates/USAGE.md) | A refitted body mass scaling model from *Nature*, holding out entire orders and withholding body temperature |
| [Which English verbs kept an irregular past tense?](science/verb-survival/USAGE.md) | A baseline based on the frequency law from *Nature*, with rhyme groups held out |
| [Perovskites with unseen cations](science/unseen-ions/USAGE.md) and [double perovskites](science/cation-pairs/USAGE.md) | The tolerance factor τ from *Science Advances* averaged over six splits. For double perovskites, the same classifier using geometric features from *PNAS* and charge differences |
| [Which protein structure should we choose from a single sequence?](science/casp-targets/USAGE.md) | AlphaFold2 model 3 with the same single-sequence input, comparing mean whole-chain Cα-lDDT on nine CASP development chains |

## Two cams to write, five to track the Moon

[![A. Lunar clock. B. Two-cam pen plotter. C. Strandbeest leg. D. Equal-mass bridges.](figures/inventions.png)](figures/inventions.png)

- **A　[Lunar clock](inventions/moon/USAGE.md)**　Gears set the mean period and five cams correct the speed. Against 3,711 NASA lunar phase events from 2026 through 2100, the simulated mean absolute timing error fell from 488.29 minutes at constant speed to **8.81 minutes**. The classical five-term model averaged 9.26 minutes.
- **B　[Mechanical writing](inventions/writer/USAGE.md)**　One cam moves the pen sideways and the other moves it up and down. Redrawing the cam boundaries around the path of the roller and slowing the pen at corners reduced mean pen-down RMS error across 26 letters from 127.91 to **3.34 µm**. After cloning, [try your own handwriting](inventions/writer/studio.html).
- **C　[Strandbeest](inventions/walker/USAGE.md)**　Changing the drive speed while keeping the leg geometry and stride length fixed reduced horizontal drift during stance from 2.863 to 0.395 mm.
- **D　[Bridges](inventions/bridge/USAGE.md)**　Redistributing the same amount of material lowered peak compliance under a moving load from 140.14 to 133.92.

We also improved the [Difference Engine carry mechanism](inventions/carry/USAGE.md), [LInK’s writing linkages](inventions/bars/USAGE.md), [solar coatings](inventions/solar/USAGE.md) and [AutoNumerics-Zero’s exponential approximation](inventions/numeric/USAGE.md). Engineering studies include [wave runup](engineering/beach-runup/USAGE.md), [pipe friction](engineering/rough-pipe/USAGE.md), [river sediment transport](engineering/river-history/USAGE.md) and [cracks in concrete beams](engineering/crack-profile/USAGE.md).

## Building an adder out of artificial life

In Lenia, moving patterns can perform logic when they collide. Route the output back along a fixed path and it can take part in the next addition. Our [four-bit accumulator](life/orbium-accumulator/USAGE.md) ran 256 sequences of 16 operations each. Every sum and every carry matched the expected value.

[![A. Self-clocked 16-bit computer. B. Orbium pulse response. C. Langton’s loops. D. Evolving a gait on ice.](figures/life.png)](figures/life.png)

- **A　[16-bit computer](life/pulse-computer/USAGE.md)**　In a 3D continuous cellular automaton we designed, each cell sees only itself and six neighbors. Arranged into a clock, memory and arithmetic circuits, the cells fetch instructions and compute the Fibonacci sequence one term at a time.
- **B　[Memory in Orbium](life/orbium-pulses/USAGE.md)**　Two groups started in the same states but received opposite pulses. After 24 steps, we gave both groups an identical second pulse. All 64 survived in one group and none survived in the other.
- **C　[Langton’s loops](life/loop-inheritance/USAGE.md)**　Spacing patterns can pass from parent to offspring. We [wrote a byte](life/loop-byte/USAGE.md) across successive generations of a lineage and recovered all 256 possible values.
- **D　[A gait for ice](life/evolved-locomotion/USAGE.md)**　After 60 generations of selection on sand and 60 more on ice, all eight lineages traveled farther on ice and less far on sand. The figure follows one lineage.

Other experiments range from [slime mold finding shortcuts](life/slime-routing/USAGE.md) and [programs in Conway’s Game of Life](life/life-assembly/USAGE.md) to [Huygens landing data](worlds/titan/USAGE.md), [models of filter feeders on Enceladus](worlds/ocean/USAGE.md), [plants competing under a fixed star](worlds/canopy/USAGE.md) and [vegetation and mineral spectra](worlds/spectra/USAGE.md).

## All experiments

The [index](EXPERIMENTS.md) links each result to its figure, verification steps and original commit.

| Area | Experiments |
| --- | ---: |
| [Scientific prediction](EXPERIMENTS.md#scientific-prediction) | 39 |
| [Artificial life](EXPERIMENTS.md#artificial-life) | 34 |
| [Engineering experiments](EXPERIMENTS.md#engineering-experiments) | 28 |
| [Invention and design](EXPERIMENTS.md#invention-and-design) | 15 |
| [Learning from examples](EXPERIMENTS.md#learning-from-examples) | 8 |
| [Planetary environments](EXPERIMENTS.md#planetary-environments) | 4 |

## Run the checks

Use Python 3.10 or later at the repository root. These commands sample the six areas, check the packing rule and the accumulator, and verify the whole collection.

```sh
python3 -B verify.py --quick
python3 -B verify.py science/bin-packing life/orbium-accumulator
python3 -B verify.py
```

Each command verifies file checksums, then uses the Python standard library to rescore the saved records or replay experiments. For full training, simulation or plotting, see each case’s `USAGE.md` and the [data guide](DATA.md).

[Earlier heuristic learning experiments](https://github.com/koriyoshi2041/heuristic-learning-experiments) · [Research and data sources](SOURCES.md)
