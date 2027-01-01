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
d=[r for r in records('sand/predictions.csv') if r['set']=='sand']
for i,q in enumerate(sorted(set(col(d,'r_k')))):
    v=sorted([r for r in d if float(r['r_k'])==q],key=lambda r:float(r['Re']))
    c=plt.cm.viridis(.05+i*.16)
    ax.scatter(col(v,'Re'),col(v,'f'),color=c,s=12,alpha=.7)
    ax.plot(col(v,'Re'),col(v,'shear'),label=f'{q:g}',color=c,lw=1.8)
ax.set(xscale='log',xlabel='Reynolds number',ylabel='Darcy friction factor',title='Sand roughness in turbulent pipe flow')
ax.legend(title='Radius / roughness',ncol=1,loc='center left',bbox_to_anchor=(1,.5))
finish(fig)
