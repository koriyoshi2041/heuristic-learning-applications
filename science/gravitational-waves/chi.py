from core import *
from scipy import fft as ft
def reweighted(x,templates,snr,bands=8):
 # Allen chi^2 with approximately equal-power bins, then PyCBC's newSNR rule.
 # Evaluate all 32,768 samples; process one frequency band at a time.
 s=psd(x)
 Z=np.asarray(templates)[:,None,:]*((freq>=32)&(freq<395))
 P=(abs(Z)**2/s)
 norm=np.sqrt(P.sum(-1)*fs*n/4)
 weight=np.cumsum(P,axis=-1)/P.sum(-1)[:,:,None]
 i=np.minimum((weight*bands).astype(np.int16),bands-1)
 corr=(np.fft.rfft(x,axis=-1)*np.conj(Z)/s*(n/norm)[:,:,None]).astype('complex64')
 energy=np.zeros(snr.shape)
 for b in range(bands):
  z=ft.ifft(corr*(i==b),n=n,axis=-1)
  energy+=abs(z)**2
 r=(bands*energy-snr*snr)/(2*bands-2)
 return snr*np.power(.5*(1+np.maximum(1,r)**3),-1/6)
