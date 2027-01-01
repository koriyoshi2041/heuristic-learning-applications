"""Read HTML tables from El-Sayed & Shuraim. For the additional two beams use values from text, Section 2 and Table 2."""
import re,html,subprocess,csv,sys,pathlib
path=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'inputs')
path.mkdir(exist_ok=True)
def rows(t):
 p=path/str(t)
 if not p.exists():subprocess.run(['curl','-fsSL','--retry','2',f'https://link.springer.com/article/10.1007/s40069-016-0168-1/tables/{t}','-o',str(p)],check=True)
 r=p.read_text();out={}
 for x in re.findall('<tr.*?</tr>',r,re.S):
  a=html.unescape(re.sub(r'<.*?>',' ',x)).split()
  if t==3:a=a[1:]
  if t==5 and a and a[0]=="Group":a=a[2:]
  if a and re.fullmatch('B[47]00-[345]-r[123]',a[0]):out[a[0]]=a[1:]
 assert len(out)==18,(t,list(out))
 return out
geom,y,rd=map(rows,(3,4,5))
r=[]
for k,a in geom.items():
 t=y[k];z=rd[k]
 if len(t)==7:f=t.pop(0)
 assert len(t)==6 and float(t[0])/2==float(t[1])==float(z[0])
 assert float(a[2])*int(a[3])==float(a[4])
 r.append(['ES16',k,250,a[2],a[4],a[-1],f,19,0,0,t[1],t[-1],z[1]])
for k,rho,V in [('S3k',1.8,51.),('PII-3',.9,43.5)]:r.append(['SS23',k,120,220,550,rho,35.,16,0,0,V,'DT',''])
with open('external.csv','w') as f:
 w=csv.writer(f);w.writerow('study id b d a pct fc agg top_pct dp Vu mode RD'.split());w.writerows(r)
