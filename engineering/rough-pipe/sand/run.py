"""Darcy f. Only Re and q=R/k available at prediction, no use of f in x except via implicit solve."""
from pathlib import Path
import os
import numpy as np, pandas as pd
from scipy.optimize import least_squares
os.chdir(Path(__file__).resolve().parent)
lg=np.log10
sand=pd.concat([pd.read_csv(n+'.csv') for n in ('train','test')],ignore_index=True)
ext=pd.read_csv('princeton.csv').drop_duplicates().copy()
ext['r_k']=ext.surface.map({'Honed':8716.,'Commercial':8065.})
forms={
    'colebrook':(), 'cheng':(), 'cheng_refit':(320,2), 
    'shear':(10,2),'bulk':(320,2),'shear_exp':(12,1.25),'afzal_type':(10.,1.),
    'shear_asymmetric':(10.,2.,1.),'bulk_asymmetric':(320.,2.,1.),
    'prl3_refit':(1.32,-3.6,3.1,.69)}
def predict(k,x,re,q):
    fr=2*lg(7.4*q)
    if k.startswith('cheng'):
        a,p=x if len(x) else (320,2)
        al=1/(1+(re/2720)**9); b=1/(1+(re/(a*q))**p)
        return (64/re)**al*((1.8*lg(re/6.8))**(-2*b)*fr**(-2*(1-b)))**(1-al)
    y=fr.copy()
    for _ in range(18):
        z=re/(np.sqrt(32)*q*y)
        sm=2*lg(re/(2.51*y))
        if k=='colebrook':
            y=-2*lg(1/(7.4*q)+2.51*y/re)
        elif k=='afzal_type':
            a,p=x
            y=-2*lg(np.exp(-(a/z)**p)/(7.4*q)+2.51*y/re)
        elif k=='prl3_refit':
            a,b,c,d=x
            y=2*lg(q)+np.sinh(a+(b+z)*np.exp(-(c*z**2)**d))
        else:
            a,p=x[:2]; h=x[2] if len(x)>2 else 1
            t=z if k.startswith('shear') else re/q
            w=np.exp(-(t/a)**p) if k=='shear_exp' else (1+(t/a)**p)**(-h)
            y=fr+w*(sm-fr)
    return 1/y**2
def values(df): return 10**df.log_Re.values,df.r_k.values,10**(df.target.values-2)
def train(df,k):
    re,q,f=values(df)
    x0=forms[k]
    if not x0: return []
    if k=='prl3_refit': lo,hi=[1.2,-4,1.,.4],[1.5,-.5,10.,1.]
    else:lo,hi=np.multiply(x0,.15),np.multiply(x0,6)
    return least_squares(lambda x:np.log(predict(k,x,re,q)/f),x0,bounds=(lo,hi)).x
def fit(df,s,qid,label):
    re,q,f=values(s)
    res=s.copy()
    res['Re']=re;res['f']=f;res['set']=label
    for k in forms:
        x=train(df,k)
        res[k]=predict(k,x,re,q)
        coefs.append(dict(model=k,excluded=qid,params=' '.join(f'{t:.8g}' for t in x)))
    return res
def summary(df):
    e=df[list(forms)].div(df.f,axis=0).sub(1).abs()*100
    tbl=e.groupby(df.r_k).mean().T
    tbl['point_avg']=e.mean()
    tbl['group_avg']=tbl.iloc[:,:-1].mean(axis=1)
    return tbl
if __name__=='__main__':
    coefs=[]
    folds=pd.concat([fit(sand[sand.r_k!=q],sand[sand.r_k==q],q,'sand') for q in sand.r_k.unique()])
    outside=fit(sand,ext,'external','external')
    print(summary(folds).round(3).to_string())
    print(summary(outside).round(3).to_string())
    pd.concat([folds,outside]).to_csv('predictions.csv',index=False)
    pd.DataFrame(coefs).to_csv('fits.csv',index=False)
    summary(folds).to_csv('sand_results.csv');summary(outside).to_csv('external_results.csv')
