from thermal import *
import pandas as pd
from datetime import date
def run():
    file=pd.read_csv('night_days.csv')
    train=file[(file.date>='2014-08-01')&(file.date<'2014-09-25')]
    fit=0.6609945853849701
    const=train.beta.median()
    out=[]
    for year in range(2014,2021):
        s=Data('SAT',year,year+1)
        day=s.dt.astype('datetime64[D]')
        dark=(s.hour>=1)&(s.hour<5)&(s.g<5)&s.valid
        r=s.t2-s.a
        yy=s.t1-s.a
        for it in file[file.date.str[:4]==str(year)].itertuples():
            d=np.datetime64(it.date)
            m,b,e=day.searchsorted(d+np.arange(3).astype('timedelta64[D]'))
            ix=np.arange(m,e)
            night=ix[(ix>=b)&dark[ix]]
            last=ix[(ix<b)&dark[ix]]
            def measure(j):return np.clip(r[j]@yy[j]/(r[j]@r[j]),0,1.25)
            if len(last)<120:continue
            z=measure(last); g=it.gain
            pred=[1, const,z,g,1-fit*(1-g),1-fit*(1-g) if g<0.8 else 1,1-0.6086949819604325*(1-it.raw)]
            out.append([it.date,g,z,it.beta,*[np.mean(np.abs(yy[night]-v*r[night])) for v in pred]])
    df=pd.DataFrame(out,columns='date gain last_beta actual_beta copy5 prior_fault last_night direct transfer gate raw_transfer'.split())
    df.to_csv('diagnose.csv',index=False)
    print('constant',const)
    for a,b in [('2014-08-01','2014-09-25'),('2014-09-27','2014-12-31'),('2017-01-01','2020-01-01'),('2020-01-01','2020-04-01'),('2020-04-03','2020-08-04')]:
        q=df[(df.date>=a)&(df.date<b)]
        print(a,len(q),q.iloc[:,4:].mean().round(4).tolist())
    for yr,group in file.groupby(file.date.str[:4]):
        v=group[group.gain<.65]
        print(yr,len(group),len(v),v.date.iloc[0] if len(v) else '- ',v.date.iloc[-1] if len(v) else '-')
if __name__=='__main__':run()
