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

d=records('confirmed-rows.csv')
fig,ax=panel()
for i,k in enumerate(['raw8','raw30','phys30','joint_ref']):
    def score(a):
        y=col(a,'label')
        pred=col(a,k)>=0
        return 2*np.sum(y*pred)/(np.sum(y)+np.sum(pred))
    v=[score([r for r in d if r['fold']==j]) for j in sorted(set(r['fold'] for r in d))]
    ax.scatter(v,[i]*len(v),color=gray,s=36,alpha=.6,label='Individual folds' if i==0 else None)
    ax.scatter(score(d),i,marker='D',s=80,color=teal,label='Pooled' if i==0 else None)
ax.set(yticks=range(4),yticklabels=['8 features','30 features','+ physics','+ catalogue'],ylim=(-.5,3.8),xlabel='F1',title='HTRU2  ·  additional pulsar measurements')
ax.legend(ncol=2,loc='upper left')
finish(fig)
