"""Frozen round 1. No global state, only the current item and feasible capacity array."""
import numpy as np
def near(x,b):
    c=int(b.max())
    h=np.bincount(b, minlength=c+1)
    h[c]=0
    if c==150:
        q=np.convolve(h,[1,2,3,2,1],mode='same')
        limit,tolerance,target,penalty,bonus,slope=22,4+3*h.sum()//10,55,800,200,5
        own=3
    else:
        q=h
        limit,tolerance,target,penalty,bonus,slope=25,0,40,800,20,1
        own=1
    g=b-x
    s=-10*(abs(g-target)+slope*np.maximum(g-target,0))-penalty*q[g]+np.where(b==c,-1000,bonus*(q[b]-own))
    s=np.where(g<limit,-300000-g,s)
    s=np.where(g<=tolerance,2000000-1000*g,s)
    return s*1000-b

def local(x,b,mode='full'):
    c=int(b.max())
    if c==100:return near(x,b)
    h=np.bincount(b,minlength=c+1)
    h[c]=0
    if mode=='exact':
        q=h*6
    else:
        q=np.convolve(h,[1,2,3,4,5,6,5,4,3,2,1],mode='same')
    t=(700+3*(x-60)-5*abs(x-60))//100
    if mode=='constant':t=6
    g=b-x
    s=-abs(g-40)+10*((b>100)&(b<c))-10*(b==c)
    if mode!='blind':
        s+=2*(np.where(b==c,0,q[b]-6)-q[g])
    s=np.where(g<22,-30000-g,s)
    s=np.where(g<=t,200000-100*g,s)
    return s*1000-b
