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
for ax,site in zip(axes,['Albula','Erlenbach']):
    d=records('Erlenbach/matched_'+site+'.csv')
    a,b=col(d,'obs')[1::2],col(d,'obs')[::2]
    lo,hi=min(a.min(),b.min())*.6,max(a.max(),b.max())*1.6
    ax.plot([lo,hi],[lo,hi],ls='--',color=gray,lw=1)
    ax.scatter(a,b,c=np.where(b>a,teal,orange),s=24,alpha=.78)
    ax.set(title=site,xscale='log',yscale='log',xlabel='Less active history (kg)',xlim=(lo,hi),ylim=(lo,hi),aspect='equal')
axes[0].set_ylabel('More active history (kg)')
finish(fig)
