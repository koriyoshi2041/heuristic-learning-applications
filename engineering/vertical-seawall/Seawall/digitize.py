# CC BY 4.0. Cecioni, Pepi & Franco, 2025. https://doi.org/10.1016/j.coastaleng.2024.104689 Fig. 6.
import pymupdf as f, csv,sys
doc=f.open(sys.argv[1] if len(sys.argv)>1 else 'new.pdf')
p=doc[5]
points=[]
for i in p.get_drawings():
 r=i['rect']
 if abs(r.width-4.792)<.02 and abs(r.height-4.792)<.02 and 74<r.x0<282 and 240<r.y0<368 and len(i['items'])==8 and i['fill']==(0.,0.,0.):
  x,y=(r.x0+r.x1)/2,(r.y0+r.y1)/2
  points.append((i['seqno'], x,y, (x-74.79)*6/(280.79-74.79),-2-(y-208.24)*4/(367.72-208.24)))
with open('cecioni.csv','w') as out:
 w=csv.writer(out);w.writerow(['id','pdf_x','pdf_y','r','log10_Qstar']);w.writerows(points)
print(len(points),len(set(tuple(i[1:]) for i in points)))
print([i[0] for i in points])
