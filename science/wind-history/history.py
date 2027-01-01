from fetch import *
tt=axis('E','time'); ix=np.where((tt>=np.datetime64('1999-12-01'))&(tt<np.datetime64('2023-01-01')))[0]
def past(i):
 return read('E','2m_temperature',f'{i}.0.0')
with f.ThreadPoolExecutor(12) as p:
 t=np.unique(ix//100)
 x=np.concatenate(list(p.map(past,t)))[ix-t[0]*100]
 assert np.isfinite(x).all()
np.savez('data/history.npz',t=tt[ix],x=x,land=read('E','land_sea_mask','0.0'))
