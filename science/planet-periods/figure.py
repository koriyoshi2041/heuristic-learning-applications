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

fixed={r['JD']:float(r['v'])-float(r['prediction']) for r in records('results/predictions.csv') if r['method']=='rule' and r['set']=='ELODIE'}
new={r['JD']:float(r['obs'])-float(r['pred']) for r in records('results/online.csv') if r['method']=='rule'}
fig,ax=panel()
for d,k,c,m in [(fixed,'Initial orbit',orange,'o'),(new,'Seasonal refit',teal,'^')]:
    ax.scatter([float(j)-2450000 for j in d],list(d.values()),color=c,label=k,alpha=.8,s=24,marker=m)
ax.axhline(0,color=gray,lw=1)
ax.set(title='51 Pegasi  ·  ELODIE follow-up',xlabel='Julian date − 2,450,000 (days)',ylabel='Observed − predicted velocity (m/s)')
ax.legend(loc='best')
finish(fig)
