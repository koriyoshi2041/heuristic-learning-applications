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
for ax,year,arms in zip(axes,[2020,2022],[[('rule', 'History', 0), ('graphcast', 'GraphCast', 1), ('pangu', 'Pangu', 2)], [('rule', 'History', 0), ('graphcast', 'GraphCast', 1), ('pangu', 'Pangu', 2)]]):
    d=records(f'{year}.csv')
    m=np.array([int(next(iter(r.values()))[5:7]) for r in d])
    for k,name,i in arms:
        a=col(d,k)
        ax.plot(range(1,13),[np.sqrt(np.mean(a[m==t])) for t in range(1,13)],marker=['o','s','^'][i],color=[teal,blue,orange][i],label=name)
    ax.set(title=str(year),xticks=[1,4,7,10,12],xlabel="Initialization month")
    ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.19))
axes[0].set_ylabel("Day-10 wind RMSE (m/s)")
lo=min(a.get_ylim()[0] for a in axes)
hi=max(a.get_ylim()[1] for a in axes)
for a in axes:a.set_ylim(lo,hi)
finish(fig)
