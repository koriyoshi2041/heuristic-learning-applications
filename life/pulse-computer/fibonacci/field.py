"""Trace all active cells in the 16-bit circuit during the first Fibonacci wrap.

This instruments the release's independent C++17 lattice solver in a temporary
directory. Only the instructions, state output and diagnostic logging change.
"""

from pathlib import Path
import sys, os, subprocess, csv, tempfile

base = Path(__file__).resolve().parent
default = base.parent
repo = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else default
wide = repo / "check/wide"
src = (wide / "wide.cpp").read_text()


def sub(a, b):
    global src
    assert src.count(a) == 1, a
    src = src.replace(a, b)


sub("int program[]={3,3,2,3,1,3,0,3};", "int program[]={3,3,3,3,3,3,3,3};")
sub(
    "vector<Cell> cell;",
    "vector<Cell> cell; vector<Point> xyz(1); vector<int> edge(1); int pathId=-1;",
)
sub(
    "int id=cell.size();points.push_back",
    "xyz.push_back(u); edge.push_back(name?-1:pathId); int id=cell.size();points.push_back",
)
sub("for(int i=0;i<pcount;i++){", "for(int i=0;i<pcount;i++){pathId=i;")
sub(
    "Cell *f=cell.data();",
    r"""Cell *f=cell.data();
 FILE *pulse=fopen("pulses.csv","w");
 fprintf(pulse,"step,x,y,z,path,state,baseline\n");""",
)
sub(
    "if(step%tick==0){",
    r"""if(step >= 23*width*tick && (step-23*width*tick)%96==0){
       for(int i:hot){
          Point r=xyz[i];
          fprintf(pulse,"%d,%d,%d,%d,%d,%d,%d\n",step,r[0],r[1],r[2],edge[i],f[i].v,f[i].q);
       }
   }
   if(step%tick==0){""",
)
sub("fclose(csv);", "fclose(pulse);fclose(csv);")
with tempfile.TemporaryDirectory(dir=base) as job:
    path = Path(job)
    (path / "field.cpp").write_text(src)
    env = os.environ.copy()
    env.update(TMPDIR=str(path), CLANG_MODULE_CACHE_PATH=str(path / "modules"))
    subprocess.run(
        [
            env.get("CXX", "c++"),
            "-O3",
            "-std=c++17",
            "-ffp-contract=off",
            "field.cpp",
            "-o",
            "field",
        ],
        cwd=path,
        check=True,
        env=env,
    )
    with (wide / "paths.txt").open() as inp:
        subprocess.run(["./field"], stdin=inp, cwd=path, check=True, env=env)
    for f in ["raw.csv", "pulses.csv"]:
        (path / f).replace(base / f)
a, b = 0, 1
d = list(csv.DictReader((base / "raw.csv").open()))
assert len(d) == 385
for i, r in enumerate(d[::16]):
    assert (int(r["A"]), int(r["B"]), int(r["PC"])) == (a, b, i % 8)
    a, b = b, (a + b) & 65535
print("Verified every instruction against expected 16-bit Fibonacci values.")

# Only the selected frame is needed for the figure.
with (base / "pulses.csv").open() as src, (base / "snapshot.csv").open("w") as dst:
    dst.write(next(src))
    for line in src:
        if line.startswith("11190912,"):
            dst.write(line)
