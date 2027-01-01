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

d=[r for r in records('beam3/reserve_predictions.csv') if r['study']=='SK08']
s=sorted(set(r['series'] for r in d))
def avg(i,g,k):
    return np.mean(col([r for r in d if r['series']==i and r['grade']==g],k))
def gap(i,k):return 100*(avg(i,'L',k)-avg(i,'H',k))/avg(i,'L','Vu')
fig,ax=panel()
a=np.array([gap(i,'Vcr') for i in s])
b=np.array([gap(i,'Vu') for i in s])-a
ax.bar(s,a,color=blue,label='At cracking',width=.64)
ax.bar(s,b,bottom=a,color=teal,label='After cracking',width=.64)
ax.set(xlabel='Matched series',ylabel='Share of low-shrinkage peak (%)',title='Shear gap between shrinkage groups')
ax.legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,-.15))
finish(fig)
