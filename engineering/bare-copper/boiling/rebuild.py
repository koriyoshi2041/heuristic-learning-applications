"""Optional PDF reading audit. From package/ run with 'uv run --with pymupdf --with numpy --with pandas python rebuild.py'. Numeric plotting points are bundled, no download needed for analysis."""
import subprocess
from pathlib import Path
from hashlib import sha256
import pymupdf as fitz
import pandas as pd,numpy as np
def get(base,sha,p):
    pdf=Path('source')/(base+'.pdf');pdf.parent.mkdir(exist_ok=True)
    url=f'https://mdpi-res.com/d_attachment/{base.split("-")[0]}/{base}/article_deploy/{base}.pdf'
    if not pdf.exists():subprocess.run(['curl','-fsSL',url,'-o',str(pdf)],check=True)
    assert sha256(pdf.read_bytes()).hexdigest()==sha
    doc=fitz.open(pdf)
    return doc[p-1].get_drawings()
out=[]
def add(c,pp,x0,x1,y0,y1,dt1,q1):
    for i,(x,y) in enumerate(pp):
        out.append(dict(curve=c,i=i+1,x=x,y=y,dT=(x-x0)*dt1/(x1-x0),q=(y-y0)*q1/(y1-y0)))
def knots(obj):
    segments=obj['items']
    return [segments[0][1]]+[s[-1]for s in segments]
a=get('energies-14-03062','60c339ae1970c212ef2a13198a8c11cdd1ac6036fc26c30758477df667991f74',8)
add('Kielce21',knots(a[392]),236.34,514.68,614.16,455.4,15,2.5)
b=get('energies-19-03460','ca76dd8a79ce3c7a94da3e6d3e09ef2a4ca1a7647fb5e24ace9fb789f3167789',17)
add('Kielce26',knots(b[47]),207.76,510.37,728.87,554.24,60,1.8)
c=get('energies-15-03108','c36087a5d32a38ef65db001a184dff95398804c3f73cf129152bfe9cdcd4c989',8)
# Star centres = average of five tips.
add('Beihang22',[np.mean([list(j[1])for j in d['items'][::2]],axis=0) for d in c[60:66]],195.06,417.12,456.72,293.88,55,5)
# Rashid et al. Fig.6 embedded 763 x 753 pixel image, manual centres.
# Use only visible marks above 150 kW/m². Partially overlapped marks uncertain ~2 pixels.
r=get('fluids-09-00110','ce73e67c19eab4f0f6e8f4500942b02d85fb9fb7ef954606be1d5e16cd5f0e09',9)
add('Rashid24_1',[(443,528),(461,506),(470,496),(481,482),(497,459),(507,445),(527,413),(542,389),(552,371),(571,337),(593,293),(606,266),(620,235),(627,220),(644,180),(656,152)],98,737,648,25,20,.8)
add('Rashid24_2',[(449,522),(469,499),(485,479),(503,454),(516,435),(526,419),(546,387),(565,352),(582,321),(604,277),(615,253),(622,238),(633,213),(650,173),(668,129)],98,737,648,25,20,.8)
add('Rashid24_3',[(453,526),(467,510),(494,478),(503,465),(516,447),(531,424),(543,406),(562,375),(581,342),(595,315),(600,307),(622,263),(645,215),(658,186),(687,119)],98,737,648,25,20,.8)
pd.DataFrame(out).to_csv('added.csv',index=False,float_format='%.8g')
