import numpy as np
def regions(zone,weight):
 return [(s,np.sqrt(weight[:,s])) for j in np.unique(zone) for s in [np.flatnonzero(zone==j)]]
def update(old,revision,groups):
 # Local corrections to the pattern of skill of each family. We only see forecasts.
 X=old[1];step=revision-old[2]
 y=np.stack([step,np.roll(revision,32,1)-old[2]])
 coef=[]
 for ids,w in groups:
  p=(X[:,:,:,ids]*w).reshape(len(X),-1)
  b=(y[:,:,:,ids]*w).reshape(2,-1)
  g=p@p.T
  # Suppress chance weights from one forecast. The global wind fields share a few modes.
  C=np.linalg.solve(g+.25*np.diag(g.diagonal())+.2*np.eye(len(g)),p@b.T)
  coef.append(C)
 return np.stack(coef)
def apply(A,X,groups):
 z=np.zeros((2,*X.shape[1:]))
 for a,(ids,w) in zip(A,groups):
  z[:,:,:,ids]=(a.T@X[:,:,:,ids].reshape(len(X),-1)).reshape(2,2,64,len(ids))
 return z
