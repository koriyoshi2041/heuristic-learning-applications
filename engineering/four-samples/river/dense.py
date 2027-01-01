"""Retain one-minute source values only around blocks used in the analysis; verify reconstruction. Optional cache builder."""
from memory import *
a=get()
keep=np.zeros(len(a),bool)
for span,q in [(1,.25),(5,.15),(10,.25)]:
 f=a.resample(str(span)+'min').discharge
 keep |= (f.transform('mean')>=q-1e-8).to_numpy()
b=a.loc[keep];b.to_csv('highflow.csv.gz')
print(b.shape)
