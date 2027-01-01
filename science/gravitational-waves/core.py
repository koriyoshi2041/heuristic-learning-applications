import os,sys,numpy as np,json,csv
from pathlib import Path
from scipy import signal,ndimage
from functools import lru_cache
os.chdir(Path(__file__).resolve().parent)

import h5py
fs=1024;n=fs*32
freq=np.fft.rfftfreq(n,1/fs)
period=1/fs
filt=signal.butter(6,[26,438],btype='bandpass',fs=4096,output='sos')
def data(k):
 a=[];starts=[]
 for m in ['H1','L1']:
  with h5py.File(f'data/{k}-{m}.hdf5','r') as f:
   starts.append(f['meta/GPSstart'][()]);a.append(f['strain/Strain'][()])
 assert starts[0]==starts[1] and np.isfinite(a).all()
 return np.array(a),float(starts[0])
def condition(a):
 b=signal.sosfiltfilt(filt,a*1.e21,axis=-1)
 b=signal.resample_poly(b,1,4,axis=-1)
 return b*signal.windows.tukey(n,.09)
def blind(a,seed):
 return np.roll(a,np.random.default_rng(seed).integers(-8*fs,8*fs),axis=-1)
@lru_cache(maxsize=80)
def model(template='reference',scale=1.):
 with h5py.File(f'data/{template}.hdf5','r') as f:q=f['template'][()]
 center=np.argmax(np.sum(q*q,axis=0))
 axis=(np.arange(q.shape[1])-center)/4096.
 rel=(np.arange(n*4)-n*2)/4096
 hp=np.interp(rel/scale,axis,q[0]/np.max(abs(q)),left=0,right=0)
 hp=signal.resample_poly(hp,1,4)
 return np.fft.rfft(np.fft.ifftshift(hp*signal.windows.tukey(n,.10)))
def psd(x):
 f,p=signal.welch(x,fs=fs,nperseg=2*fs,noverlap=fs,average='median',axis=-1)
 P=np.stack([np.interp(freq,f,r) for r in p])
 return P
def match(x,templates):
 fft=np.fft.rfft(x,axis=-1);s=psd(x)
 mask=(freq>=32)&(freq<395)
 Z=np.asarray(templates)[:,None,:]*mask
 # Only positive frequencies participate. Normalize each quadrature using the PSD.
 h=np.conj(Z)/s
 norm=np.sqrt((abs(Z)**2/s).sum(-1)*fs*n/4)
 a=np.zeros((len(Z),2,n),dtype=complex);a[:,:,:len(freq)]=fft*h
 z=np.fft.ifft(a,axis=-1)*n/norm[:,:,None]
 return abs(z)
def pick(scores,kind):
 h=scores[:,0];l=ndimage.maximum_filter1d(scores[:,1],size=23,axis=-1,mode='wrap')
 if kind=='single':v=h
 if kind=='max':v=np.maximum(h,l)
 if kind=='network':v=np.sqrt(h*h+l*l)
 if kind=='weak':v=np.minimum(h,l)
 if kind=='geom':v=np.sqrt(h*l)
 if kind=='cap':v=np.sqrt(np.minimum(h,2*l)**2+np.minimum(l,2*h)**2)
 m,t=np.unravel_index(v.argmax(),v.shape)
 return np.array([v[m,t],float(t/fs),float(m),h[m,t],l[m,t]])
def truth(k,start,seed):
 gps=list(json.loads(Path('data/'+k+'.json').read_text())['events'].values())[0]['GPS']
 return (gps-start+np.random.default_rng(seed).integers(-8*fs,8*fs)/fs)%32
if __name__=='__main__':
 for j,k in enumerate(['GW150914','GW151226']):
  a,start=data(k);x=blind(condition(a),100+j);y=truth(k,start,100+j)
  print(k,'shifted target',y)
  for label,h in [('reference',model()),('compressed',model('reference',.35)),('other',model('GW151226-template'))]:
   s=match(x,[h]);print(label,'own peaks',np.max(s,axis=-1).round(2),'picked')
   for kind in ['network','weak','cap']:
    print(kind,pick(s,kind).round(3),flush=True)
