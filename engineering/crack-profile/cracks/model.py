import numpy as np
def fits(y,a,b,p1,p2,p):
 d=b-a
 line=np.polyval(np.polyfit(y,d,1),y) if len(y)>1 else d
 scale=(p-p2)/(p2-p1)
 return dict(Pivot=b+scale*np.maximum(line,0),last=b,ratio=b*p/p2,
  sec=np.maximum(0,b+scale*d),secpos=b+scale*np.maximum(d,0),mean=b+scale*max(0,d.mean()),
  origin=p*(p1*a+p2*b)/(p1**2+p2**2))
