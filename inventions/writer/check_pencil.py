"""Check the live JS solver against the independent NumPy geometry, including new shapes."""

import subprocess, json, csv
from pathlib import Path
import numpy as np
from unseen import target, examples
import machine as m

script = """const api=require('./pencil.js'),lines=JSON.parse(require('fs').readFileSync(0,'utf8'));
const result=lines.map(p=>[false,true].map(slow=>{
 let z=api.solve([p],true,false,slow);
 let a=api.roller(z.rx,4,.125),b=api.roller(z.ry,4,.125);
 return [Array.from(z.rx),Array.from(z.ry),Array.from(a),Array.from(b)]
})); console.log(JSON.stringify(result));"""
cases = [
    (name, k, closed, target(v, closed))
    for name, k, closed, v in examples()
    if (name, k)
    in (
        ("ellipse", "0.8"),
        ("star", "9x0.35"),
        ("lissajous", "2x3"),
        ("zigzag", "5"),
        ("spiral", "4"),
    )
]
payload = [np.vstack([q, q[0]]).tolist() if closed else q.tolist() for name, k, closed, q in cases]
out = json.loads(
    subprocess.run(
        ["node", "-e", script],
        check=True,
        text=True,
        input=json.dumps(payload),
        capture_output=True,
    ).stdout
)
with open("js_check.csv", "w") as f:
    w = csv.writer(f)
    w.writerow("name test design max_radial_diff_mm max_position_diff_mm".split())
    for (name, k, closed, q), vals in zip(cases, out):
        for key, row in zip(("roll", "new"), vals):
            r, p, b = m.build(q, key)
            y = m.contact(r, 4, m.R, 0.125)
            dr = np.abs(r - np.array(row[:2]).T).max()
            dy = np.linalg.norm(y - np.array(row[2:]).T, axis=1).max()
            print(name, k, key, dr, dy)
            w.writerow((name, k, key, dr, dy))
