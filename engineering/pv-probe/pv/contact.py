from thermal import *
import pandas as pd
# Offset vs reduced contact. Calibrate to bright periods in each window and transfer to subsequent dim hours and night.
def replay():
    rows=[];days=[]
    for yr in [2014,2015,2016,2017,2018,2019,2020]:
        s=Data('SAT',yr,yr+1)
        p=json.loads(Path('SAT_params.json').read_text());s.state(p['mean_dyn'])
        args,w=json.loads(Path('SAT_rule.json').read_text())['chosen']
        expect=s.t2+s.feats(np.arange(len(s.y)),*args)@w
        date=s.dt.astype('datetime64[D]')
        # event-specific diagnostic: use 5 as reference for 10. Weather-only contrast is daytime calibrated.
        y=s.t1-s.a; x=expect-s.a
        lit=(s.g>=700)&(s.g<1000)&(s.v>=1)&(s.v<4)&s.valid
        # Night test uses direct second sensor, since the contrast model is fitted only in daylight.
        k=(s.hour>=1)&(s.hour<5)&(s.g<5)&s.valid
        partial=s.valid&(s.g>=200)&(s.g<600)
        # Blind check per calendar day using only the previous daytime for calibration
        for d in np.unique(date[lit]):
            a,b=date.searchsorted([d,d+np.timedelta64(2,'D')])
            ix=np.arange(a,b)
            train=ix[(date[ix]==d)&lit[ix]]
            night=ix[(date[ix]>d)&k[ix]]; test=ix[(date[ix]>d)&partial[ix]]
            if len(train)<30 or len(night)<120 or len(test)<30:continue
            off=np.median(y[train]-x[train]);alpha=np.clip(x[train]@y[train]/(x[train]@x[train]),0,1.25)
            xx=s.t2[night]-s.a[night]
            ds=[str(d),len(train),alpha,off,np.median(y[night]-xx),np.median(xx),np.median(y[night])]
            for uu,vv in [(x[test],y[test]),(xx,y[night])]:
                ds.extend(np.mean(abs(vv-est)) for est in [uu,uu+off,uu*alpha])
            days.append(ds)
    t=pd.DataFrame(days,columns='date n alpha offset night_gap night5 night10 dim_ref dim_offset dim_gain night_ref night_offset night_gain'.split())
    t.to_csv('contact_days.csv',index=False)
    for name,a,b in [('before_service','2014-08-01','2014-09-25'),('after_service','2014-09-27','2014-12-31'),('calibration','2015-01-01','2017-01-01'),('2017-19','2017-01-01','2020-01-01'),('winter2020','2020-01-01','2020-04-01'),('spring2020','2020-04-03','2020-08-04')]:
        r=t[(t.date>=a)&(t.date<b)]
        rows.append([name,len(r),*r.iloc[:,2:7].median(),*r.iloc[:,7:].mean()])
    summary=pd.DataFrame(rows,columns=['phase','pairs',*t.columns[2:]])
    summary.to_csv('contact.csv',index=False)
    print(summary.round(3).to_string(index=False))
if __name__=='__main__':replay()
