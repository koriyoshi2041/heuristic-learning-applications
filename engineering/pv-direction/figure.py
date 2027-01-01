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

fig,axes=panel(2)
for ax,k,name in zip(axes,['Fixed','SAT'],['Fixed array','Tracker']):
    d=[r for r in records('pv/probe_months.csv') if r['array']==k and r['strategy']=='information' and r['month']<'2020']
    x,y=col(d,'E'),col(d,'N')
    z=1.1*max(max(abs(x)),max(abs(y)))
    ax.plot([-z,z],[-z,z],ls='--',color=gray,lw=1)
    ax.plot([-z,z],[z,-z],ls='--',color=gray,lw=1)
    ax.scatter(x,y,c=np.where(col(d,'right')>0,teal,orange),s=28)
    ax.set(title=name,xlabel='East component',xlim=(-z,z),ylim=(-z,z),aspect='equal')
axes[0].set_ylabel('North component')
finish(fig)
