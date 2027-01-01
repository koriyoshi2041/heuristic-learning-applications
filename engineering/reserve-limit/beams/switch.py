"""Exploratory second stage. All parameter fits still use only the original 48 beams.
The comparison families were constructed after the independent data had been read.
"""
from independent import *
from scipy.optimize import differential_evolution
def branch(tr):
    area,v,w,B,N,P,Z=feat(tr)
    s=tr.a.to_numpy()/tr.d.to_numpy()
    f=tr.fc.to_numpy()
    y=tr.Vu.to_numpy()/area
    observed={}
    def fit_grid(case,power):
        def raw(bs,F,W,S,Bb,V,Nn):
            c,l=bs
            g=c*Bb*(F/30)**power
            if case=='angle': return g*(3/S)**l
            if case=='width': return g/(1+W/l)
            if case=='angle_depth': return g*(3/S)**l*(250/tr.d.to_numpy())**.25
            if case=='angle_relative':return g*(3/S)**l*(V/Nn)
            if case=='angle_root':return g*(3/S)**l*np.sqrt(V/Nn)
            if case=='decay':return g*np.exp(-W/l)
            if case=='switch':return V+l*Bb*np.maximum(0,1-(V/g)**2)
            if case=='one':return g
        def score(bs):
            cap=raw(bs,f,w,s,B,v,N)
            return np.mean(np.log(np.maximum(v,cap)/y)**2)
        bounds=[(.01,10),(.001,10)] if case!='one' else [(.01,10),(0,0)]
        optimum=differential_evolution(score,bounds,seed=416,tol=1e-7,maxiter=65)
        key=case+'_'+str(power)
        observed[key]=[float(i) for i in optimum.x]
        return raw,optimum.x
    opts={}
    for k in ['angle','width','angle_depth','angle_relative','angle_root','decay','switch','one']:
        for p in [0,.25,.5]: opts[k+'_'+str(p)]=fit_grid(k,p)
    def execute(data):
        area,v,w,B,N,P,Z=feat(data)
        s=data.a.to_numpy()/data.d.to_numpy()
        f=data.fc.to_numpy()
        out=pd.DataFrame({'bridge':B,'opening_mm':w,'Vcr':v*area,'area_kN_MPa':area})
        for key,(raw,beta) in opts.items():
            if key.startswith('angle_depth'):
                c,l=beta
                fc=c*B*(f/30)**float(key.split('_')[-1])*(3/s)**l*(250/data.d.to_numpy())**.25
            else:
                fc=raw(beta,f,w,s,B,v,N)
            out[key]=area*np.maximum(v,fc)
        return out
    return execute,observed
if __name__=='__main__':
    import json
    model,weights=branch(training())
    (path/'switch_params.json').write_text(json.dumps(weights,indent=2))
    t=trials()
    labels={'new':t.stage=='new','seen':t.stage=='seen','slender':t.stage!='short','short':t.stage=='short'}
    sc,predictions=results(t,model(t),labels,'switch')
    print(sc[sc.group=='slender'].sort_values('peak_MAPE').round(3).to_string(index=False))
    print(predictions[['id','Vcr','Vu','angle_0','switch_0','one_0']].round(2).to_string(index=False))
