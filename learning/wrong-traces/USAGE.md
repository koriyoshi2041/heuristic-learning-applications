# Learning when to stop from incorrect graph walks

![Learning when to stop from incorrect graph walks](figure.png)

**Figure 1.** All three runs use the same incorrect trajectories. The first two scores allow standalone arrows. Strict scoring requires names only.

On 64 eight-hop questions, state-specific labels gave 19 complete routes and 9 full answers. Shuffled labels and step-specific stop rates each gave zero.

Each prompt lists two bids and directed links. The model must choose the requested bidder, follow each outgoing link, then stop at the end. Each run starts from Qwen2.5-0.5B-Instruct after zero- and one-hop instruction tuning. Stage two samples 512 examples from 221 traces for 64 rank-eight adapter updates. The 64 eight-hop questions use 32 new graphs, each queried for the lowest and highest bidder. Training and test names come from separate pools. Every transition in zero-train.json leads to a wrong successor. The final name is still a terminal node. Training retains graph information through the stop labels. On 43 of 64 responses the state-specific model emitted arrows. Strict scoring gives 2 complete routes and 1 full answer. The audit scores greedy outputs in answers.json against graphs.json and checks graph-paired intervals for the eight-hop set using 10,000 resamples.

Run the offline audit from this directory with Python 3.10+ and its standard library.

```sh
python3 -B check.py
```

For optional retraining on Apple Silicon, use Python 3.12, MLX 0.33, mlx-lm 0.32, tokenizers 0.23 and NumPy. Set QWEN_DIR to the local unquantized [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775) directory containing model.safetensors and the tokenizer. Stage two reuses the saved trajectory pool in accepted.json. Each model was trained once. New runs write separate prediction files and may differ slightly in greedy decoding.

```sh
python3 -B train.py atomic
for tag in zero shuffled hazard
do
  python3 -B train.py "$tag"
done
```

[Settle preprint · Background on binary stopping losses](https://arxiv.org/html/2609.38997v1#S2)

## 转移全错的轨迹如何教会模型停走

**图1。** 三组使用完全相同的错误轨迹。前两种计分允许独立箭头，严格整题分只接受姓名。

64道八跳题中，依据当前位置学习停走可走完19条路线、答对9题。同一步内打乱标签或只给停止率，两组均为零。

每道题给出两个人的报价和一组有向边。模型要选出指定的报价人，沿边逐一列出姓名，到终点停下。起点是学过零跳和一步查表的Qwen2.5-0.5B-Instruct。第二阶段从221条轨迹抽取512个样本，对秩8的适配器更新64步。64道八跳题取自32张新图，每张分别问最低与最高报价人。训练与测试使用不同的姓名池。zero-train.json中每次转移都走错，最后一个人仍是图上终点。停止标签保留了原图中的信息。依据位置学停走的模型有43次写出箭头，严格格式下仅走完2条路线、答对1题。脚本用graphs.json对照answers.json中的贪心解码，按图配对重采样一万次，复核八跳组区间。

在本目录用Python 3.10及以上版本离线复核，仅需标准库。

```sh
python3 -B check.py
```

如需在Apple Silicon上重新训练，使用Python 3.12、MLX 0.33、mlx-lm 0.32、tokenizers 0.23及NumPy。将QWEN_DIR设为未量化的[Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775)本地目录，目录中应包含model.safetensors和分词器。第二阶段从accepted.json保存的原轨迹池开始。每种条件训练一次，重跑会另存预测，贪心解码可能略有差异。

```sh
python3 -B train.py atomic
for tag in zero shuffled hazard
do
  python3 -B train.py "$tag"
done
```

[Settle预印本 · 二元停止损失的背景](https://arxiv.org/html/2609.38997v1#S2)
