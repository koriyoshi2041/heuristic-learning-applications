from pathlib import Path
from tokenizers import Tokenizer
import json, numpy as np, hashlib

p = Path("../src/generalization/dubois2022value/prompts.jsonl")
if __name__ == "__main__":
    t = Tokenizer.from_file("tokenizer.json")
    print(t.encode(" <<").ids, t.encode(">>").ids)
    stop = t.encode(">>", add_special_tokens=False).ids[0]
    start = t.encode(" <<", add_special_tokens=False).ids[0]
    print(start, stop)
    t.enable_truncation(max_length=32768)
    seqs = []
    for line in p.open():
        text = json.loads(line)["text"]
        row = t.encode(text).ids
        idx = [i for i, v in enumerate(row) if v == start]
        assert row.count(stop) in [len(idx), len(idx) - 1]
        assert all(row[i + 2] == stop for i in idx if i + 2 < len(row))
        seqs.append(
            [
                len(idx),
                row.count(stop),
                sum(i + 2 < len(row) for i in idx),
                sum(i + 1 < len(row) for i in idx),
                sum(i + 2 < len(row) - 1 for i in idx),
            ]
        )
    print(len(seqs), np.array(seqs).sum(0), seqs[:3])
    np.savetxt("counts.csv", seqs, fmt="%d", delimiter=",")
