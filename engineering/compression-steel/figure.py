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

d=[r for r in records('steel/crack_predictions.csv') if r['target']=='True']
arms=[('peak_kN', 'Previous model'), ('transformed', 'Transformed section')]
fig,axes=panel(2)
obs=col(d,'Vu')
y=np.stack([col(d,k) for k,name in arms])
lo=min(obs.min(),y.min())
hi=max(obs.max(),y.max())
pad=(hi-lo)*.05
lo,hi=(lo*.75,hi*1.25) if False else (lo-pad,hi+pad)
for ax,v,(_,name),c in zip(axes,y,arms,[blue,teal]):
    ax.scatter(obs,v,color=c,s=20 if len(d)<100 else 10,alpha=.7 if len(d)<100 else .36,edgecolor='none')
    if False:ax.set(xscale='log',yscale='log')
    ax.plot([lo,hi],[lo,hi],lw=1.2,ls='--',color=gray)
    ax.set(xlim=(lo,hi),ylim=(lo,hi),xlabel='Measured peak shear (kN)',title=name,aspect='equal')
axes[0].set_ylabel('Predicted peak shear (kN)')
finish(fig)
