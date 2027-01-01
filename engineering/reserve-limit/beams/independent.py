"""Independent studies. No target from these tests is used for fitting."""
from formula import *
def trials():
    rows=[]
    def add(stage,study,key,b,d,a,pc,f,Vcr,Vu,mode):
        rows.append([stage,study,key,b,d,a,pc,f,Vcr,Vu,mode])
    # Main external studies: detailed results first retrieved after freezing formula.py.
    for key,s,f,vc,vu in [
       ('NSC-I',3,38,75,75),('NSC-II',3.5,38,78,78),('NSC-III',4,36,76.5,76.5),
       ('HSC-I',3,133,85.5,142),('HSC-II',3.5,116,85,93),('HSC-III',4,114,85,85),
       ('HSC-IV',3,165,81,226),('HSC-V',3.5,194,77,80),('HSC-VI',4,183,75,105.5)]:
        add('new','PM13',key,200,250,s*250,3*506.7/50000*100,f,vc,vu,'DT' if vc==vu else 'SC')
    for s,vc,vu in [(2,1.67,3.02),(3,1.48,2.53),(4,1.26,1.98)]:
        add('new' if s>=2.5 else 'short','K02','FHB1-'+str(s),125,212,212*s,1.5,62.6,vc*26.5,vu*26.5,'shear')
    # Supplementary studies: some outcomes had already been read while looking for data.
    for key,b,d,a,As,f,Pc,Pu in [('OA-1',310,461,1829,2580,22.6,60,75),('OA-2',305,466,2286,3225,23.7,65,80),('OA-3',307,462,3200,3870,37.6,70,85)]:
        add('seen','BS63',key,b,d,a,100*As/(b*d),f,Pc*4.448221615/2,Pu*4.448221615/2,'DT')
    for key,d,pc,f,vc,vu in [('R2C1',172,2.3,27.92,50,57.5),('R3C1',154,3.2,30.24,62.5,67.5)]:
        add('seen','S13',key,120,d,450,pc,f,vc,vu,'shear')
    for key,d,s,pc,f,pc1,pu1 in [('M1',211,1.65,1.05,19.87,70,136),('M2',190.5,1.83,2.9,49.49,100,218),('M3',190.5,1.83,3.5,60.10,126,222),('M4',211,1.65,1.05,23.21,66,162)]:
        add('short','SCC14',key,d*0+180,d,d*s,pc,f,pc1/2,pu1/2,'shear')
    return pd.DataFrame(rows,columns='stage study id b d a rho_percent fc Vcr Vu mode'.split())
def results(t,preds,labels,save):
    cols=preds.columns[4:]
    full=pd.concat([t.reset_index(drop=True),preds.drop(columns='Vcr')],axis=1)
    full['obs_inc']=t.Vu-t.Vcr
    if 'path' in preds: full['path_inc']=preds.path-t.Vcr
    assert (full[cols].ge(full.Vcr-1e-8,axis=0)).all().all()
    scores=[]
    for g,subset in labels.items():
        a=full[subset].copy()
        for name in cols:
            dc=a[name]-a.Vu
            e=100*abs(dc/a.Vu)
            scores.append([g,name,len(a),e.mean(),e.groupby(a.study).mean().mean(),abs(dc).mean(),(abs(dc)/a.area_kN_MPa).mean(),(dc/a.area_kN_MPa).mean(),a.obs_inc.mean(),(a[name]-a.Vcr).mean()])
    sc=pd.DataFrame(scores,columns='group model n peak_MAPE study_mean_MAPE reserve_MAE_kN reserve_MAE_MPa reserve_bias_MPa mean_observed_kN mean_predicted_kN'.split())
    sc.to_csv(path/(save+'_scores.csv'),index=False)
    full.to_csv(path/(save+'_predictions.csv'),index=False)
    return sc,full
if __name__=='__main__':
    import json
    t=trials()
    t.to_csv(path/'independent.csv',index=False)
    pred,coef=fit(training())
    assert all(np.allclose(coef[k],v) for k,v in json.loads((path/'frozen.json').read_text()).items())
    labels={'new':t.stage=='new','seen':t.stage=='seen','slender':t.stage!='short','short':t.stage=='short'}
    for k in t.study.unique():
        labels[k]=t.study==k
    sc,predicted=results(t,pred(t),labels,'primary')
    print(sc[sc.group=='new'].round(3).to_string(index=False))
    print(sc.pivot(index='group',columns='model',values='peak_MAPE').round(2))
    print(predicted[['study','id','Vcr','Vu','path','opening_mm','Niwa_floor','obs_inc','path_inc']].round(3).to_string(index=False))
