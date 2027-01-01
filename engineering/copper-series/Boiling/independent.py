"""Freeze hyperparameters from the 6 original groups, score the distinct Kielce curve.
Requires pymupdf 1.24.14 or later for vector PDF input. Run after boil.py.
"""
import ast
from boil import families, Path, hashlib, urllib, np, pd
import pymupdf as fitz
pdf=Path('energies-18-04471.pdf')
if pdf.exists() or __import__('os').environ.get('REDIGITIZE')=='1':
    if not pdf.exists():
        urllib.request.urlretrieve('https://mdpi-res.com/d_attachment/energies/energies-18-04471/article_deploy/energies-18-04471.pdf',pdf)
    assert hashlib.sha256(pdf.read_bytes()).hexdigest()=='c2cc3f76f8533575b3c7330c648c8f6d5297c04fa390a5312361cf3b532e54ac'
    doc=fitz.open(pdf)
    # Fig.14 x axis: ΔT=0..35 K. Log y axis q=1..1000 kW/m².
    # Filled blue circles identify DI water. Exclude the legend sample at x~374.
    data=[]
    for obj in doc[15].get_drawings():
        if not (obj['fill'] and obj['fill'][0]<.2):continue
        l,t,r,b=obj['rect']
        x,y=(l+r)/2,(t+b)/2
        if x<350 and y<200 and abs(r-l-4.92)<.1:
            data.append((10**(3*(231.065-y)/(231.065-78.365))/1000,35*(x-209.349)/(492.009-209.349)))
    assert len(data)==9
    curve=pd.DataFrame(data,columns=['q_MW_m2','dT_K']).sort_values('q_MW_m2')
    # Cross-check the independently drawn axes in Fig.15a: q=0..1000 kW/m²,
    # h=0..100 kW/(m² K). These are the same experiments, not an extra sample.
    cross=[]
    for obj in doc[17].get_drawings():
        if not (obj['fill'] and .8<obj['fill'][0]<.95): continue
        l,t,r,b=obj['rect']
        x,y=(l+r)/2,(t+b)/2
        if x<285 and 97<y<209 and abs(r-l-6.96)<.1:
            q=(x-83.992)/(282.652-83.992)
            h=100*(209.12-y)/(209.12-79.82)
            cross.append((q,1000*q/h))
    assert len(cross)==9
    curve['q_Fig15']=np.array(sorted(cross))[:,0]
    curve['dT_Fig15']=np.array(sorted(cross))[:,1]
    curve['role']=np.select([curve.q_MW_m2<.15,curve.q_MW_m2<=.5],['unused','calibration'],default='evaluation')
    curve.to_csv('kielce_curve.csv',index=False,float_format='%.8g')
else:
    curve=pd.read_csv('kielce_curve.csv')
    assert len(curve)==9 and abs(curve.dT_K-curve.dT_Fig15).max()<.015
ca,ts=[curve[curve.role==tag]for tag in ('calibration','evaluation')]
preds,stats=families(ca.q_MW_m2.values,ca.dT_K.values,ts.q_MW_m2.values)
z=[]
for model,hyper in pd.read_csv('frozen.csv').values:
    k=ast.literal_eval(hyper) if hyper!='-' else '-'
    pred=preds[model][k]
    z.append({'model':model,'hyper':hyper,'mae_K':abs(pred-ts.dT_K).mean(),**dict(zip(ts.q_MW_m2.round(5).astype(str),pred))})
r=pd.DataFrame(z).sort_values('mae_K')
r.to_csv('kielce_scores.csv',index=False,float_format='%.8g')
print(curve.to_string(index=False))
print(r.round(4).to_string(index=False))

u,v=stats
print("Kielce B without penalty",u/v,"B with frozen penalty",(u+.2*1.5)/(v+.2))
# Paired bootstrap over six research groups. No refitting, descriptive only.
from itertools import product
g=pd.read_csv('groups.csv')
i=np.array(list(product(range(len(g)), repeat=len(g))))
for baseline in ['Rohsenow','Shrink_power']:
    e=(g[baseline]-g.Signed_series).to_numpy()
    print("paired gain over",baseline,e.mean(),"bootstrap interval",np.quantile(e[i].mean(axis=1),[.025,.975]))
