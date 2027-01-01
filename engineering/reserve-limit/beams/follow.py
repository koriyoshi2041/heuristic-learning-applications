"""Read a subsequent series after capping the angle term. Report both load conventions."""
from independent import *
import json
coeff=json.loads((path/'switch_params.json').read_text())['angle_depth_0.5']
def branch(t):
    area,v,w,B,N,P,Z=feat(t)
    s=t.a.to_numpy()/t.d.to_numpy()
    return np.maximum(v,coeff[0]*B*np.sqrt(t.fc.to_numpy()/30)*(3/np.maximum(3,s))**coeff[1]*(250/t.d.to_numpy())**.25)*area
t=trials()
forecast,_=fit(training())
test=forecast(t)
test['cap']=branch(t)
slender=t.stage!='short'
sc,p=results(t,test,{'slender':slender,'short':~slender,'PM13':t.study=='PM13'},'capped')
print(sc[sc.model=='cap'])
print(p[['study','id','Vcr','Vu','cap']].round(1).to_string(index=False))
# Only use rows with no web reinforcement. Table 4, Buildings 2021 11 576.
rows=[
 ('B30-1',32.44,2,120.3,280.8),('B30-2',36.51,2,131.8,319.5),('B30-3',38.22,2,150.2,343.8),('B30-4',39.08,2,138.6,285.1),
 ('B40-1',40.87,2,150,351.7),('B40-2',43.42,2,192.5,380.8),('B40-3',46.25,2,179,419.2),('B40-4',49.01,2,195,353.3),
 ('B40-5',49.01,1,356.8,950),('B40-6',49.01,3,153.8,153.8),('B50-1',54,2,151.5,382.7),
 ('B50-2',59.7,2,161.5,513.2),('B50-3',60.5,2,197,460.4),('B50-4',64.8,2,217,466.7)]
u=pd.DataFrame(rows,columns=['id','fcu','s','cr_table','u_table'])
u['study']='PF21'
u['b']=200;u['d']=260;u['a']=260*u.s
u['rho_percent']=100*3*490.9/(200*260)
for frac in [.8,1]:
    u['fc']=u.fcu*frac
    for div in [1,2]:
        u['Vcr']=u.cr_table/div
        u['Vu']=u.u_table/div
        p=forecast(u)
        p['cap']=branch(u)
        sc,raw=results(u,p,{'all':u.s>0,'s1':u.s==1,'s2':u.s==2,'s3':u.s==3},'PF21_f'+str(int(100*frac))+'_div'+str(div))
        print(frac,div,sc[(sc.group=='all')&(sc.model.isin(['path','cap','Phoeuk_floor','Niwa_floor','no_reserve']))][['model','peak_MAPE','reserve_MAE_kN']].round(2).to_string(index=False))
