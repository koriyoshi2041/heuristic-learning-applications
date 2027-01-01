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
for ax,k,label in zip(axes,['network','cap'],['Network score','Capped score']):
    t=float(next(r['threshold'] for r in records('results/summary.csv') if r['bank']=='joint' and r['rule']==k))
    d=[r for r in records('results/o3.csv') if r['bank']=='joint' and r['rule']==k]
    dt=np.abs(col(d,'t')-col(d,'true'))
    x=np.minimum(dt,32-dt)
    y=col(d,'score')/t
    hit=(x<=.1)&(y>1)
    ax.scatter(x[~hit],y[~hit],s=28,marker='x',color=orange)
    ax.scatter(x[hit],y[hit],s=22,alpha=.74,color=teal)
    ax.axvline(.1,lw=1,ls='--',color=gray)
    ax.axhline(1,lw=1,ls='--',color=gray)
    ax.set(xscale='symlog',xlim=(-.0002,18),yscale='log',xlabel='Timing error (s)',title=f'{label}  ·  {sum(hit)}/70')
    ax.set_xscale('symlog',linthresh=.001)
    ax.set_xticks([0,.001,.01,.1,1,10],['0','.001','.01','.1','1','10'])
axes[0].set_ylabel('Score / detection threshold')
lo=min(a.get_ylim()[0] for a in axes)
hi=max(a.get_ylim()[1] for a in axes)
for a in axes:a.set_ylim(lo,hi)
finish(fig)
