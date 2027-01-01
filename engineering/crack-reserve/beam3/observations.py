"""Reconstruct the numeric data extracted from the journal tables.
No specimen was selected on its measured result. Strain units are microstrain.
"""
from pathlib import Path
import csv

def external():
    rows=[]
    # Sato & Kawakane (2008) tables 5, 6, 7. H/L = high/low autogenous shrinkage.
    # b,d(mm), rho(%), and Table 6 fc, Ec, ft measured at loading (MPa, GPa, MPa).
    # Each replicate gives (prestrain,Vcr[kN],Vpeak[kN],failure mode).
    # DT=diagonal tension, SC=shear compression, SCy=after yielding
    def g(series,grade,b,d,r,fc,Ec,ft,*measurements):
        for i,(eps,vc,vu,mode) in enumerate(measurements):
            get=lambda vals: vals[i] if isinstance(vals,tuple) else vals
            key=series+'-'+grade+'AS'+str(int(d/10))+('-'+'ABC'[i] if len(measurements)>1 else '')
            rows.append(['SK08',key,series+'-'+str(d),grade,b,d,3,r,get(fc),get(Ec),get(ft),eps,vc,vu,mode])
    g('I','H',150,250,1.53,115,42.9,6.2,(-331,60,66,'DT'),(-360,53,53,'DT'))
    g('I','L',150,250,1.53,101,39.9,5.7,(-66,57,68,'DT'),(-39,59,67,'DT'))
    g('I','H',200,234,3.39,115,42.9,6.2,(-242,101,159,'SC'),(-225,101,158,'SC'))
    g('I','L',200,234,3.39,101,39.9,5.7,(-16,109,181,'SC'),(-24,101,158,'SC'))
    g('II','H',150,250,2.70,127,42.3,4.9,(-192,67,67,'DT'))
    g('II','L',150,250,2.70,113,39.8,4.5,(-23,74,140,'SC'))
    g('III','H',150,500,1.53,(124,121,128),(48.8,49.9,49.1),(7.3,7.5,6.6),(-234,110,116,'DT'),(-247,114,114,'DT'),(-238,113,127,'DT'))
    g('III','L',150,500,1.53,(120,121,117),(49.8,48.9,49.8),(6.3,7.8,8.3),(-40,116,137,'SCy'),(-6,120,135,'SCy'),(-22,125,142,'SCy'))
    g('IV','H',150,500,2.06,115,47.6,6.7,(-225,103,110,'DT'),(-228,109,112,'DT'))
    g('IV','L',150,500,2.06,109,48,7.3,(-1,126,242,'SC'),(-6,129,150,'DT'))
    g('V','H',300,250,1.55,121,46.4,6.9,(-227,118,136,'DT'),(-242,127,127,'DT'))
    g('V','L',300,250,1.55,117,46.5,6.7,(-59,128,239,'SC'),(-50,132,181,'SC'))
    g('V','H',300,500,1.59,117,47.3,6.7,(-310,177,180,'DT'),(-310,182,182,'DT'))
    g('V','L',300,500,1.59,124,48.0,7.4,(-69,197,219,'DT'),(-77,214,303,'SC'))
    g('V','H',300,1000,1.59,123,47.3,6.6,(-284,254,254,'DT'),(-294,240,467,'SC'))
    g('V','L',300,1000,1.59,126,50.7,7.4,(-33,296,647,'SC'),(-37,311,677,'SC'))
    # Japanese JSCE (2017), Tables 3, 4. No reported Vu column, hence blank.
    def j(mix,d,fc,Ec,ft,e1,v1,e2,v2,modeB='DT'):
        for letter,eps,v,mode in zip('AB',[e1,e2],[v1,v2],['DT',modeB]):
            rows.append(['JS17',mix+'-'+str(d)+'-'+letter,mix[-2:]+'-'+str(d),mix[0],300,d,3,1.03 if d==250 else 1.06,fc,Ec,ft,eps,v,None,mode])
    j('LS50',250,39.6,25.2,3.1,-26,81,-24,88)
    j('LS50',500,40.5,25.3,3.2,-47,130,-39,148)
    j('LS50',1000,40.4,25.2,3.2,-73,241,-57,232)
    j('HS50',250,40.0,21.4,3.0,-291,79,-288,78,'SC')
    j('HS50',500,43.0,21.5,3.1,-307,140,-302,131)
    j('HS50',1000,43.1,21.5,3.1,-234,198,-246,208)
    j('LS35',250,58.6,29.4,4.0,-71,110,-56,110,'SC')
    j('LS35',500,51.8,29.4,3.7,-30,152,-4,155)
    j('LS35',1000,54.7,29.4,3.6,2,242,-23,250)
    j('HS35',250,51.9,22.7,3.4,-405,96,-409,90)
    j('HS35',500,53.1,23.3,3.4,-376,150,-321,161)
    j('HS35',1000,52.7,23.3,3.4,-329,182,-318,224)
    cols='study id series grade b d ad rho_percent fc Ec_GPa ft eps_micro Vcr Vu mode'.split()
    with Path(__file__).with_name('measurements.csv').open('w',newline='') as file:
        csv.writer(file).writerows([cols,*rows])
    return [dict(zip(cols,row)) for row in rows]
