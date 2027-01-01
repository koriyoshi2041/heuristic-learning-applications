"""Candidate and controls for independent data. Time in multiples of observed half recovery time."""
from math import log,sqrt
import numpy as np
def curve(u,key):
 u=np.asarray(u,dtype=float)
 if key=='G':return (1+(2**.75-1)*u**2)**(-4/3)
 if key=='U':return np.exp2(-u**2)
 if key=='E':return np.exp2(-u)
 if key=='RC':return (1+1.67834699001666*u)*np.exp(-1.67834699001666*u)
 if key=='C':return np.exp2(-u**3)
 if key=='D':return np.exp2(-u**1.5)
 if key=='L':return np.maximum(0,1-u/2)
 raise KeyError(key)
models='G U E RC C D L'.split()
