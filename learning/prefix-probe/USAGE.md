# Next-name ranking on fixed prefixes

![Next-name ranking on fixed prefixes](figure.png)

**Figure 1.** The correct start and every previous name are supplied. Names restrict choices to the graph. ¹ Full vocabulary excludes the two stop tokens.

Among graph names, all eight next-name rankings were correct on 2/64 questions after one-hop training, 48/64 after stopping supervision and 17/64 after stopping supervision on incorrect transitions.

Each prompt lists two bids and directed links. The model must choose the requested bidder, follow each outgoing link, then stop at the end. Each run starts from Qwen2.5-0.5B-Instruct after zero- and one-hop instruction tuning. Stage two samples 512 examples from 221 traces for 64 rank-eight adapter updates. The 64 eight-hop questions use 32 new graphs, each queried for the lowest and highest bidder. Training and test names come from separate pools. At each step the model ranks the next token on the reference path. An external rule determines when to stop. On incorrect training transitions, widening the candidate set from graph names to all non-stop tokens lowers the eight-hop count from 17 to 3. The audit rebuilds the correct path from graphs.json and checks token choices in probe.json using probe-vocab.json. The optional rerun produces oracle-*.json for the three model conditions.

Run the offline audit from this directory with Python 3.10+ and its standard library.

```sh
python3 -B check.py
```

For optional retraining on Apple Silicon, use Python 3.12, MLX 0.33, mlx-lm 0.32, tokenizers 0.23 and NumPy. Set QWEN_DIR to the local unquantized [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775) directory containing model.safetensors and the tokenizer. Stage two reuses the saved trajectory pool in accepted.json. Each model was trained once. New runs write separate prediction files and may differ slightly in greedy decoding.

```sh
python3 -B train.py atomic
python3 -B train.py halt
python3 -B train.py zero
python3 -B probe.py
```

[Settle preprint · Background on binary stopping losses](https://arxiv.org/html/2609.38997v1#S2)

## 固定正确前缀时下一人怎么排

**图1。** 提供正确起点及之前所有姓名。姓名组只在图内选择。¹ 全词表组排除两个结束词元。

给定正确前缀并仅在图内姓名中选择时，八步全部选对的分别为一步基础模型2/64、原轨迹停走组48/64、错误轨迹停走组17/64。

每道题给出两个人的报价和一组有向边。模型要选出指定的报价人，沿边逐一列出姓名，到终点停下。起点是学过零跳和一步查表的Qwen2.5-0.5B-Instruct。第二阶段从221条轨迹抽取512个样本，对秩8的适配器更新64步。64道八跳题取自32张新图，每张分别问最低与最高报价人。训练与测试使用不同的姓名池。在标准路径的每个位置，模型对下一个词元排序，外部规则负责停止。错误轨迹组把候选从图内姓名扩展到所有非结束词元后，八步全对从17题降至3题。脚本从graphs.json重建路径，用probe-vocab.json核对probe.json中的词元选择。可选重跑会为三种模型分别生成oracle-*.json文件。

在本目录用Python 3.10及以上版本离线复核，仅需标准库。

```sh
python3 -B check.py
```

如需在Apple Silicon上重新训练，使用Python 3.12、MLX 0.33、mlx-lm 0.32、tokenizers 0.23及NumPy。将QWEN_DIR设为未量化的[Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775)本地目录，目录中应包含model.safetensors和分词器。第二阶段从accepted.json保存的原轨迹池开始。每种条件训练一次，重跑会另存预测，贪心解码可能略有差异。

```sh
python3 -B train.py atomic
python3 -B train.py halt
python3 -B train.py zero
python3 -B probe.py
```

[Settle预印本 · 二元停止损失的背景](https://arxiv.org/html/2609.38997v1#S2)
