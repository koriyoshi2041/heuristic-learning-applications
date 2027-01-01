from setup import *
def freq_design(f):
 a=2*np.pi*f*(t-t0)
 return np.c_[np.sin(a),np.cos(a)]
def experiment(mask,f=.309):
 X=design()[mask];v=y[mask];h=w[mask]
 Z=freq_design(f)[mask];M=np.column_stack([X,Z])
 b=np.linalg.lstsq(M*h[:,None],v*h,rcond=None)[0]
 r=(v-M@b)
 c=np.linalg.pinv((M*h[:,None]).T@(M*h[:,None]))[-2:,-2:]*np.sum((h*r)**2)/(len(v)-np.linalg.matrix_rank(M))
 return b[-2:],np.sqrt(np.diag(c))
def power(z,times,freq):
 # Window with no floating mean: squared modulus of the normalized sampling transform.
 return np.abs(np.exp(2j*np.pi*(times-times.mean())[None,:]*freq[:,None])@z/np.sum(z))**2
def assess():
 freq=np.linspace(.1,.5,10001)
 p=power(np.ones(len(t)),t,freq)
 win=np.flatnonzero((p[1:-1]>p[:-2])&(p[1:-1]>p[2:]))+1
 print('cadence peaks',[(round(1/freq[i],5),round(float(p[i]),4)) for i in win[np.argsort(-p[win])[:8]]])
 f=1/3.2357411175;print('at planet window',power(np.ones(len(t)),t,np.array([f])))
 print('groups',np.bincount(s),'nights',len(np.unique(np.floor(t))))
 with open('results/seasons.csv','w') as out:
  c=csv.writer(out);c.writerow(['years','A','B','amp','A_se','B_se'])
  for k in range(5):
   masks=[(str(2008+k),s==k),('omit'+str(2008+k),s!=k)] if k<4 else [('ALL',s>=0)]
   for label,m in masks:
    a,err=experiment(m,f);print(label,a.round(3),round(np.linalg.norm(a),3),err.round(3));c.writerow([label,*a,np.linalg.norm(a),*err])
if __name__=='__main__':assess()
