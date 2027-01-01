"""Move sampled image centers uniformly by up to two pixels. Keep each flux split fixed."""
from pathlib import Path
import numpy as np
import pandas as pd
p=Path(__file__).resolve().parent
if (p/'package').exists(): p=p/'package'
d=pd.read_csv(p/'lee_measurements.csv')
rng=np.random.default_rng(2718)
samples=[]
for g in ['1L','Pil']:
    def series(surface):
        z=d[d.surface==surface+'-'+g]
        q=z.q.to_numpy(); t=z.dT.to_numpy()
        dq=np.where(z.fig==11,.4/462.,3/720.)
        dt=np.where(z.fig==11,25/630.,40/981.)
        return q,t,dq,dt
    cq,ct,dcq,dct=series('Cu')
    oq,ot,doq,dot=series('CuO')
    for i in range(3000):
        u,v,x,y=[m+dm*rng.uniform(-2,2,len(m)) for m,dm in [(cq,dcq),(ct,dct),(oq,doq),(ot,dot)]]
        def pair(low):
            keep=(cq<=.5)==low
            mask=(oq>=.15)&(oq<=1.05)&((oq<=.5)==low)
            mask&=(x>=min(u[keep]))&(x<=max(u[keep]))
            return x[mask],y[mask]-np.interp(x[mask],u[keep],v[keep])
        a,b=pair(True)
        h,k=pair(False)
        assert len(a)==len(h)==4
        val={'D240':np.interp(.24,x,y)-np.interp(.24,u,v),'D1000':np.interp(1.,x,y)-np.interp(1.,u,v)}
        for name,f in [('constant',lambda t: t**0),('cubic',lambda t:t**(1/3)),('activation',lambda t:np.sqrt(t+.2))]:
            A,B=np.linalg.lstsq(np.c_[f(a),a],b,rcond=None)[0]
            val[name+'_MAE']=np.mean(abs(A*f(h)+B*h-k))
            if name=='constant':val.update(b=B,intersection=-A/B*1000)
        samples.append(dict(geometry=g,**val))
r=pd.DataFrame(samples).groupby('geometry').quantile([.025,.5,.975])
print(r.to_string())
r.to_csv(Path(__file__).resolve().parent/'lee_reading.csv',float_format='%.7g')
