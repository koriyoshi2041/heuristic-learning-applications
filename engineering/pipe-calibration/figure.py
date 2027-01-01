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

def pipe(re,q):
    a=1/(1+(re/2720)**9)
    b=1/(1+(re/(320*q))**2)
    cheng=(re/64)**(-a)*(1.8*math.log10(re/6.8))**(-2*(1-a)*b)*(2*math.log10(7.4*q))**(-2*(1-a)*(1-b))
    lo,hi=1,100
    for _ in range(80):
        mid=(lo+hi)/2
        if mid+2*math.log10(1/(7.4*q)+2.51*mid/re)>0: hi=mid
        else:lo=mid
    return cheng,1/mid**2

fig,axes=panel(2)
for ax,(name,q) in zip(axes,[('Honed',8716),('Commercial',8065)]):
    v=sorted(set((10**float(r['log_Re']),10**(float(r['target'])-2)) for r in records('sand/princeton.csv') if r['surface']==name))
    x,y=np.array(v).T
    a,b=np.array([pipe(t,q) for t in x]).T
    j=np.argmax(abs(np.log(b/a)))
    w=np.log(y[j]/a[j])/abs(np.log(b[j]/a[j]))
    for z,k,c in [(a,'Cheng',blue),(b,'Colebrook',orange),(a**(1-w)*b**w,'Calibrated',teal)]:
        ax.plot(x,z,color=c,label=k)
    ax.scatter(x,y,color='#193240',s=19)
    ax.scatter(x[j],y[j],marker='o',facecolor='none',edgecolor=orange,s=110,zorder=5)
    ax.set(xscale='log',xlabel='Reynolds number',title=name)
    ax.legend()
axes[0].set_ylabel('Darcy friction factor')
finish(fig)
