"""Render figure.png from the archived observations with NumPy and Matplotlib."""
from pathlib import Path
import os, csv, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
os.chdir(Path(__file__).resolve().parent)
plt.rcParams.update({"font.size":12,"axes.spines.top":False,"axes.spines.right":False,
                     "axes.edgecolor":"#71818b","axes.labelcolor":"#243b4b",
                     "text.color":"#183043","xtick.color":"#243b4b","ytick.color":"#243b4b",
                     "axes.titlepad":14,"axes.titleweight":"medium","legend.frameon":False,
                     "axes.axisbelow":True,"axes.grid":True,"grid.color":"#e2e9ed","grid.linewidth":.7,
                     "legend.fontsize":10,"lines.linewidth":2,"lines.markersize":5})
teal,blue,orange,gray = "#007f80","#365a94","#c25c25","#7a8697"
def records(path):
    with open(path,encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
def col(d,k):
    return np.array([float(r[k]) for r in d])
def panel(n=1):
    return plt.subplots(1,n,figsize=(9.1,5.2 if n==1 else 4.6),layout="constrained")
def finish(fig):
    fig.savefig("figure.png",dpi=210,facecolor="white")
    plt.close(fig)

fig,ax=panel()
d=[r for r in records('river/design_sites.csv') if r['size']=='4']
v=[]
for k in sorted(set(r['group'] for r in d)):
    def err(arm):return np.mean(col([r for r in d if r['group']==k and r['design']==arm],'blend'))
    v.append(err('random')-err('strata'))
v=np.sort(v)
ax.bar(np.arange(1,len(v)+1),v,width=.9,color=np.where(v>0,teal,orange))
ax.axhline(0,color=gray,lw=1)
ax.set(xlabel='Group ranked by improvement',ylabel='Reduction in mean absolute log error',title='Four samples per site')
finish(fig)
