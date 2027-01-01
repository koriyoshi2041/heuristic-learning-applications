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
d=records('Rivers/audit.csv')
pairs=sorted(set((r['group'],r['site']) for r in d))
for k,name,c in [('R75','R75',gray),('GB4','GB4',blue),('simple','Activity rule',teal)]:
    v=[]
    for group,site in pairs:
        a=[r for r in d if r['group']==group and r['site']==site]
        v.append(np.mean(np.abs(col(a,k)-col(a,'y'))))
    ax.step(sorted(v),np.arange(1,len(v)+1)/len(v),color=c,label=name,where='post')
ax.set(xlabel='Mean absolute log error at a site',ylabel='Fraction of sites at or below error',title='Bedload transport across river sites')
ax.legend()
finish(fig)
