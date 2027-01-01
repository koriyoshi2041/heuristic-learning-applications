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

d=[r for r in records('predictions.csv') if 2002<=int(r['year'])<=2017]
fig,ax=panel()
leads=sorted(set(int(r['lead']) for r in d))
for k,name,c,mark in [('CNN','CNN',orange,'s'),('season_ridge','Seasonal ridge',blue,'^'),('rule','Adjacent seasons',teal,'o')]:
    v=[]
    for lead in leads:
        groups=[[r for r in d if int(r['lead'])==lead and int(r['start_month'])==m] for m in range(1,13)]
        v.append(np.mean([np.corrcoef(col(g,k),col(g,'GODAS'))[0,1] for g in groups]))
    ax.plot(leads,v,color=c,label=name,marker=mark)
ax.set(xlabel='Lead (months)',ylabel='Mean correlation with GODAS',title='Seasonal Niño 3.4 forecasts, 2002–2017',xticks=leads[::2])
ax.legend()
finish(fig)
