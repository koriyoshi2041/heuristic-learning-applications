import subprocess,ctypes,sys,os,json
import numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from numpy.ctypeslib import ndpointer
if not Path('heat.so').exists() or Path('heat.c').stat().st_mtime>Path('heat.so').stat().st_mtime:
    subprocess.run(['cc','-shared','-fPIC','-O3','heat.c','-o','heat.so'],check=True)
fn=ctypes.CDLL('./heat.so').recur
fn.argtypes=[ctypes.c_int]+3*[ndpointer(np.float64,1,flags='C_CONTIGUOUS')]
fn.restype=None
def filt(x,k):
    y=np.empty(len(k));fn(len(k),np.ascontiguousarray(x,dtype=float),np.ascontiguousarray(k,dtype=float),y);return y
def rmse(x):
    return np.sqrt(np.mean(x*x))
def years(dt):return dt.astype('datetime64[Y]').astype(int)+1970
class Data:
    def __init__(self,arr,start=2015,end=2017):
        z=np.load('panels.npz')
        date=z['date']
        sel=slice(*date.searchsorted([np.datetime64(str(y)) for y in (start,end)]))
        self.dt=date[sel]
        def col(k):return z[k][sel].astype(float)
        self.arr=arr
        a=col('WS_Temp_Air_Outdoor_Amb')
        d=col('WS_Wind_Direction_Avg')
        v=col('WS_Wind_Speed_Avg')
        g1,g2=[col(k) for k in z.files if k.startswith(arr+'_Irradiance')]
        self.t1,self.t2=[col(k) for k in z.files if k.startswith(arr+'_Temp_PV')]
        self.volt=col(arr+'_DC_Voltage_PV_String')
        self.y=(self.t1+self.t2)/2
        self.d=self.t1-self.t2
        good=(a>=-35)&(a<55)&(d>=0)&(d<=360)&(v>=0)&(v<40)&(g1>=-30)&(g2>=-30)&(g1<=1600)&(g2<=1600)
        j=np.arange(len(a)); reset=(~good)|(j==0)|(self.dt.astype(int)%1440==0)
        self.reset=reset
        self.age=j-np.maximum.accumulate(np.where(reset,j,0))
        self.a=np.where(good,a,20)
        self.g=np.where(good,np.maximum(0,(g1+g2)/2),0)
        self.dg=np.where(good,g1-g2,0)
        self.v=np.where(good,v,0)
        self.r=np.deg2rad(np.where(good,d,0))
        self.yrs=years(self.dt)
        self.hour=self.dt.astype(int)%1440/60.
        self.valid=(self.age>=30)&(self.t1>=-35)&(self.t1<=100)&(self.t2>=-35)&(self.t2<=100)
        self.score=self.valid&(self.g>=200)
    def predict(self,p,kind='dyn'):
        U=p[0]+p[1]*self.v
        if 'angle' in kind:
            U=U+self.v*(p[4]*np.sin(self.r)+p[5]*np.cos(self.r))
        U=np.maximum(U,6)
        eq=self.a+(self.g+p[2])/U
        if kind=='static':return eq
        k=np.exp(-U*60/p[3]) if kind!='constant' else np.full_like(U,np.exp(-30*60/p[3]))
        k[self.reset]=0
        return filt(eq,k)
    def calibrate(self,y,kind='dyn',base=None):
        ii=np.where(self.score&(self.yrs==2015))[0]
        n=3 if kind=='static' else 6 if 'angle' in kind else 4
        init=([25.,5.,-40.,14000.] if base is None else list(base))+[0,0]
        lo=[8,0,-200,2000,-6,-6];hi=[60,18,150,50000,6,6]
        def err(p):return self.predict(p,kind)[ii]-y[ii]
        return least_squares(err,init[:n],bounds=(lo[:n],hi[:n]),ftol=1e-6,xtol=1e-6,x_scale='jac',max_nfev=30).x.tolist()
    def state(self,p):
        self.mid=self.predict(p)
        self.x=self.mid-self.a
        self.u=p[0]+p[1]*self.v
        self.K=np.exp(-self.u*60/p[3]);self.K[self.reset]=0
        self.deq=self.g+p[2]-self.u*self.x
    def reg(self,mode='dir',power=1.,mult=1.,order=1,theta=None):
        # Thermal contrast obeys C dD/dt + U D = -x dU + dG - dC dT/dt
        u=self.u; x=self.x; v=self.v; r=self.r if theta is None else theta
        K=self.K
        for f in [np.ones_like(x),1/u,x/u,x*v/u,self.deq/u]:
            yield filt(f,K)
        if mode=='none':return
        if mode=='clock':
            for t in [self.dg/u,x*np.sin(self.hour*np.pi/12)/u,x*np.cos(self.hour*np.pi/12)/u]:
                yield filt(t,K)
            return
        amp=(np.ones_like(x) if mode=='unheated' else x)*v**power/u
        keep=(K**(1/mult) if mult else np.zeros_like(K))
        for h in range(1,order+1):
            for f in (np.sin(h*r),np.cos(h*r)):
                yield filt(amp*f,keep)
    def feats(self,ix,*args,**kw):
        return np.stack([v[ix] for v in self.reg(*args,**kw)],axis=1)
def train(arr):
    s=Data(arr,2015,2016)
    param={}
    for name,y in [('mean',s.y),('1',s.t1),('2',s.t2)]:
        for mode in (['dyn'] if name=='mean' else ['static','constant','dyn','angle']):
            p=s.calibrate(y,mode,param.get(name+'_dyn'))
            param[name+'_'+mode]=p
            print(arr,name,mode,np.round(p,4),flush=True)
    Path(arr+'_params.json').write_text(json.dumps(param,indent=2))
if __name__=='__main__':
    for arr in ['Fixed','SAT']:train(arr)
