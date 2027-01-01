from thirty import *
import re,hashlib
def atnf():
    source=root/'source/atnf1.29.db'
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='613a9e0f60944984c34081500731630dfab48ae1ad3c7e602e19c279db8ceca8'
    entries=[]
    for z in source.read_text(encoding='latin1').split('@'):
        m={s.split()[0]:s.split()[1:] for s in z.splitlines() if len(s.split())>=2 and not s.startswith('#')}
        p=m.get('P0',m.get('F0'));d=m.get('DM')
        if p is None or d is None:continue
        def date(t):
            y=int(re.search(r'(\d\d)[a-z]?$',t).group(1))
            return 1900+y if y>=60 else 2000+y
        year=max(date(p[-1]),date(d[-1]))
        if year>2006:continue
        period=float(p[0]) if 'P0' in m else 1/float(p[0])
        if period<=0 or float(d[0])<=0:continue
        entries.append((m['PSRJ'][0],period*1000,float(d[0]),p[-1],d[-1],year))
    return pd.DataFrame(entries,columns='source period dm ref_p ref_dm year'.split())
def search(period,dm,P,D,harmonic=True):
    # Distances in log-period and regularized log-DM. Account for period aliases.
    vals=[]
    modes=[1]+([.5,2,3,4,5,6,7,8,9,10,12,14,16,.25,1/3] if harmonic else [])
    U=np.tile(np.arange(len(P)),len(modes))
    H=np.repeat(np.array(modes),len(P))
    per=P[U]/H;disp=D[U]
    tmp=np.log(dm+20)
    tmp2=np.log(disp+20)
    for s,t in [(1e-4,.04),(2e-5,.09),(.0005,.018)]:
        q=np.c_[np.log(period)/s,tmp/t]
        a=np.c_[np.log(per)/s,tmp2/t]
        dist,k=cKDTree(a).query(q,k=3)
        j=k[:,0]
        vals.extend([dist[:,0],dist[:,1],dist[:,0]/(dist[:,1]+1e-9),abs(per[j]-period)/period,abs(1e3/per[j]-1e3/period),abs(disp[j]-dm),abs(tmp-tmp2[j]),np.log(H[j]),np.log(disp[j]+1)])
    return np.column_stack(vals)
def table():
    df=atnf()
    print('ATNF count/year',len(df),df.year.min(),df.year.max(),flush=True)
    df.to_csv(root/'reference.csv',index=False)
    p,s,d,w=E[:,11:15].T
    A=search(p,d,df.period.to_numpy(),df.dm.to_numpy())
    B=search(p,d,df.period.to_numpy(),df.dm.to_numpy(),False)
    return np.column_stack([A,B,A[:,4]*540,A[:,5]/(p*w+.05),A[:,4]*s,A[:,5]/(p*w+.05)*s,A[:,4]/w])
def inspect():
    T=table();np.save(root/'catalog.npy',T)
    i,v,t=split(511683)
    for a in [0,9,18,27]:
        for b in [.5,1,2,4,10]:
            print(a,b,np.bincount(y[i[T[i,a]<b]],minlength=2),flush=True)
if __name__=='__main__':inspect()
