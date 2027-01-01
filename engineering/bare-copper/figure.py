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
d=[r for r in records('boiling/predictions.csv') if r['phase']=='added']
for k,label,c,m in [('Rohsenow','Rohsenow',blue,'o'),('Series_frozen','Earlier correction',gray,'s'),('Activation','Activation',teal,'^')]:
    a=[r for r in d if r['model']==k]
    ax.scatter(col(a,'measured'),col(a,'predicted')-col(a,'measured'),label=label,color=c,marker=m,s=36,alpha=.83)
ax.axhline(0,ls='--',lw=1,color=gray)
ax.set(xlabel='Measured superheat (K)',ylabel='Prediction error (K)',title='Bare copper  ·  additional measurements')
ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,-.25))
finish(fig)
