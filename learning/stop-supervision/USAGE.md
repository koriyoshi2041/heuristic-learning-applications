# Stop supervision or next-token imitation?

![Stop supervision or next-token imitation?](figure.png)

**Figure 1.** Both models saw the same trajectories. Route credit allows either bidder as the starting point. The full task requires the requested bidder.

On 64 eight-hop questions, stopping supervision completed 43 routes versus 4 for imitation. Requiring the right bidder as well gave 20 versus 2.

Each prompt lists two bids and directed links. The model must choose the requested bidder, follow each outgoing link, then stop at the end. Each run starts from Qwen2.5-0.5B-Instruct after zero- and one-hop instruction tuning. Stage two samples 512 examples from 221 traces for 64 rank-eight adapter updates. The 64 eight-hop questions use 32 new graphs, each queried for the lowest and highest bidder. Training and test names come from separate pools. The mixed-length split pairs a two-hop and an eight-hop route. Both scores require the exact name sequence and a correct stop within 32 tokens, allowing standalone arrows as separators. The audit scores greedy outputs in answers.json against graphs.json and checks graph-paired intervals for the eight-hop set using 10,000 resamples.

Run the offline audit from this directory with Python 3.10+ and its standard library.

```sh
python3 -B check.py
```

For optional retraining on Apple Silicon, use Python 3.12, MLX 0.33, mlx-lm 0.32, tokenizers 0.23 and NumPy. Set QWEN_DIR to the local unquantized [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775) directory containing model.safetensors and the tokenizer. Stage two reuses the saved trajectory pool in accepted.json. Each model was trained once. New runs write separate prediction files and may differ slightly in greedy decoding.

```sh
python3 -B train.py atomic
python3 -B train.py grown
python3 -B train.py halt
```

[Settle preprint · Background on binary stopping losses](https://arxiv.org/html/2609.38997v1#S2)

## 学习停走还是逐词模仿

**图1。** 两组看到相同轨迹。路线分允许任选一名报价人起步。整题分要求选中题目指定的人。

64道八跳题中，学习停走走完43条路线，逐词模仿走完4条。再要求选对报价人，分别答对20题和2题。

每道题给出两个人的报价和一组有向边。模型要选出指定的报价人，沿边逐一列出姓名，到终点停下。起点是学过零跳和一步查表的Qwen2.5-0.5B-Instruct。第二阶段从221条轨迹抽取512个样本，对秩8的适配器更新64步。64道八跳题取自32张新图，每张分别问最低与最高报价人。训练与测试使用不同的姓名池。混合长度组每图有一条两跳路线和一条八跳路线。两种计分均要求姓名序列完整，并在32个词元内正确结束，允许独立箭头作为分隔符。脚本用graphs.json对照answers.json中的贪心解码，按图配对重采样一万次，复核八跳组区间。

在本目录用Python 3.10及以上版本离线复核，仅需标准库。

```sh
python3 -B check.py
```

如需在Apple Silicon上重新训练，使用Python 3.12、MLX 0.33、mlx-lm 0.32、tokenizers 0.23及NumPy。将QWEN_DIR设为未量化的[Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775)本地目录，目录中应包含model.safetensors和分词器。第二阶段从accepted.json保存的原轨迹池开始。每种条件训练一次，重跑会另存预测，贪心解码可能略有差异。

```sh
python3 -B train.py atomic
python3 -B train.py grown
python3 -B train.py halt
```

[Settle预印本 · 二元停止损失的背景](https://arxiv.org/html/2609.38997v1#S2)
