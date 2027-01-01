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

d=[r for r in records('swiss/dynamics_preds_ln.csv') if True]
cases=['Albula', 'Erlenbach', 'Avancon']
arms=[('static', 'Static'), ('arx', 'ARX'), ('change', 'Change rule')]
x=np.arange(len(cases))
w=.78/len(arms)
fig,ax=panel()
for i,((key,label),color) in enumerate(zip(arms,[gray,blue,teal,orange])):
    values=[]
    for item in cases:
        group=[r for r in d if r['site']==item]
        a=col(group,key)
        values.append(np.mean(abs(a-col(group,'Y'))))
    ax.bar(x+(i-(len(arms)-1)/2)*w,values,width=w*.91,color=color,label=label)
ax.set(xticks=x,xticklabels=['Albula', 'Erlenbach', 'Avancon'],ylabel='Mean absolute log error',title='Bedload transport at three Swiss sites')
ax.legend(loc='lower center',ncol=len(arms),bbox_to_anchor=(.5,-.22))
finish(fig)
