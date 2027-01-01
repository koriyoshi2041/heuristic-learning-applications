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

d=records('bins.csv')
fig,ax=panel()
for i,k in enumerate(['OR1','OR2','OR3','OR4','U1000']):
    def counts(m):return {r['instance']:int(r['bins']) for r in d if r['group']==k and r['method']==m}
    a,b=counts('Fun'),counts('Local')
    v=np.array([a[k]-b[k] for k in a])
    for j,n in enumerate(sorted(set(v))):
        x=np.linspace(-.16,.16,sum(v==n)) if sum(v==n)>1 else [0]
        ax.scatter(i+np.array(x),[n]*len(x),s=18,alpha=.65,color=teal if n>0 else orange if n<0 else gray)
    ax.plot([i-.25,i+.25],[np.mean(v)]*2,color=blue,lw=2.5)
ax.set(xticks=range(5),xticklabels=['OR1','OR2','OR3','OR4','U1000'],ylabel='Bins saved vs. FunSearch',xlabel='Instance family',title='Online packing on matched item sequences')
ax.axhline(0,lw=1,color=gray,ls='--')
finish(fig)
