"""Inputs have axes (start, component, longitude, latitude) on the 64 by 32 grid."""
import numpy as np
def blur(x):
 return .5*x+.125*(np.roll(x,1,-2)+np.roll(x,-1,-2)+x[:,:,:,np.r_[1:32,31]]+x[:,:,:,np.r_[0,0:31]])
def pair(now,old,z):
 x=now-z;l=old-z;b=blur(x);d=blur(l)
 return z+.78*b+.2*d+.56*(x-b)+.24*(l-d)
