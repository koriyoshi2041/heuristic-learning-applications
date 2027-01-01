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
d=[r for r in records('pv/Fixed_test.csv') if r['model'] in ('dyn','chosen','tree')]
years=sorted(set(r['year'] for r in d))
x=np.arange(len(years))
for i,(k,name,c) in enumerate([('dyn','Dynamic',gray),('chosen','Wind direction',teal),('tree','Tree',blue)]):
    y=[float(next(r['gap_RMSE'] for r in d if r['model']==k and r['year']==t)) for t in years]
    ax.bar(x+(i-1)*.23,y,width=.215,label=name,color=c)
ax.set(xticks=x,xticklabels=years,ylabel='Temperature gap RMSE (°C)',title='Fixed photovoltaic array')
ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.09))
finish(fig)
