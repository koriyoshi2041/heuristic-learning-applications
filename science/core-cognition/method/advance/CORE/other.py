"""Read the fixed CORE games split locally."""

import pyarrow.parquet as pq
from pathlib import Path
import numpy as np
import re

files = ["test.parquet", "train-00000-of-00003.parquet"]


def read(name, train=False):
    path = Path("../CORE-lamp") / files[int(train)]
    return (
        pq.read_table(path, filters=[("study", "=", name)], columns=["text"])
        .to_pandas()
        .text.tolist()
    )
