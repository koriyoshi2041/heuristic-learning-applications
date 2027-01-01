# Swapping the destinations of the second edges

![Swapping the destinations of the second edges](figure.png)

**Figure 1.** Each pair must pass on both graphs. The two questions per base graph ask for the lowest and highest bidder.

Among 48 matched pairs, the one-hop checkpoint chose both graph names correctly 16 times. Stopping supervision raised this to 47 on original traces and 38 on incorrect traces.

Each prompt lists two bids and directed links. The model must choose the requested bidder, follow each outgoing link, then stop at the end. Each run starts from Qwen2.5-0.5B-Instruct after zero- and one-hop instruction tuning. Stage two samples 512 examples from 221 traces for 64 rank-eight adapter updates. This diagnostic reuses 24 graphs from the long split. For each requested start, the first edge stays fixed while the second destination changes. Both prefixes still require continuing. The check compares saved token choices with both graph versions and the paired records in switch.csv. The audit rebuilds the correct path from graphs.json and checks token choices in probe.json using probe-vocab.json. The optional rerun produces oracle-*.json for the three model conditions.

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

## 对调第二步的去向

**图1。** 原图和改图都选对才计一分。每张基础图分别询问最低和最高报价人。

48组成对测试中，限定图内姓名时，一步基础模型有16组两题都对。学习停走后原轨迹组为47组，错误轨迹组为38组。

每道题给出两个人的报价和一组有向边。模型要选出指定的报价人，沿边逐一列出姓名，到终点停下。起点是学过零跳和一步查表的Qwen2.5-0.5B-Instruct。第二阶段从221条轨迹抽取512个样本，对秩8的适配器更新64步。这项诊断复用long组的24张图。第一条边保持不变，第二条边改换终点。两种前缀下都应继续。脚本将已存首选词元与原图、改图和switch.csv的配对记录核对。脚本从graphs.json重建路径，用probe-vocab.json核对probe.json中的词元选择。可选重跑会为三种模型分别生成oracle-*.json文件。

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
