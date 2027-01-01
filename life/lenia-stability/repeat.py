"""Run with Python 3 and a C++17 compiler on PATH. Redirect stdout to repeat.csv."""
from pathlib import Path
import json, os, subprocess, tempfile
here = Path(__file__).resolve().parent
spec = json.loads((here/'spec.json').read_text())
data = ' '.join(map(str,spec['kernel']))+'\n'+ '\n'.join(' '.join(map(str,q)) for q in spec['seed'])
with tempfile.TemporaryDirectory() as work:
    executable = str(Path(work)/'repeat')
    subprocess.run([os.environ.get('CXX','c++'),'-std=c++17','-O3','-ffp-contract=off',str(here/'repeat.cpp'),'-o',executable],check=True)
    subprocess.run([executable], text=True,input=data,check=True)
