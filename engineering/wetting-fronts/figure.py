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
d=[r for r in records('fronts/runs.csv') if r['res']=='128']
for i,k in enumerate(['uniform','independent','isolated','continuous']):
    g=[r for r in d if r['case']==k]
    v=col(g,'t90')/col(g,'t50')
    ax.scatter(i+np.linspace(-.13,.13,len(v)),v,s=24,color=teal,alpha=.56)
    ax.plot([i-.2,i+.2],[np.mean(v)]*2,color=blue,lw=2)
ax.set(xticks=range(4),xticklabels=['Uniform','Independent','Isolated','Continuous'],ylabel='Coverage time ratio  t₉₀ / t₅₀',title='Spreading fronts on a periodic surface')
finish(fig)
