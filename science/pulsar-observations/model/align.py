from common import *
import tarfile,io,hashlib,json,urllib.request
from scipy.spatial import cKDTree
def load_external():
    p=root/'source/pfl.tar.gz'
    if not p.exists():urllib.request.urlretrieve('https://ndownloader.figshare.com/files/2254187',p)
    assert p.stat().st_size==85463293 and hashlib.md5(p.read_bytes()).hexdigest()=='cc276f94909ff78e2afa65ea953b8f3a'
    with tarfile.open(p,'r:gz') as a:
        paths=[i for i in a if 'HTRU2/ARFF/Non-discretized/Combined' in i.name and i.name.endswith('.arff')]
        assert len(paths)==1
        f=a.extractfile(paths[0]).read().decode().splitlines()
        print(paths[0].name)
    start=[i for i,s in enumerate(f) if s.lower().strip()=='@data'][0]+1
    t=pd.read_csv(io.StringIO('\n'.join(f[start:])),header=None,comment='%',na_values=['?'])
    print(t.shape);return t
def align(t):
    x=t.to_numpy()[:,:8]
    assert np.isfinite(x).all()
    scale=np.maximum(1,np.max(np.abs(X),axis=0))
    distance,indices=cKDTree(x/scale).query(X/scale,k=2,p=np.inf)
    a=indices[:,0]
    print('Quantiles nearest / next nearest (rescaled max difference):',np.quantile(distance,[0,.001,.5,.95,.999,1],axis=0))
    print('matched at 1e-7',np.sum(distance[:,0]<1e-7),'unique matching',len(np.unique(a)))
    held=t.to_numpy()[a,:]
    print('Maximum absolute difference in each column',np.max(abs(held[:,:8]-X),axis=0))
    # All identification and tolerance checks use only the eight measured quantities.
    assert len(x)==len(N)==len(np.unique(a)) and np.max(distance[:,0])<1e-7 and np.min(distance[:,1])>1e-7
    assert np.array_equal(held[:,30],y)
    assert held.shape==(len(y),31)
    out=pd.DataFrame(held[:,8:30],columns=[f'Score{i+1}' for i in range(22)])
    print('Extra entries not finite',np.sum(~np.isfinite(out),axis=0).to_dict())
    pd.DataFrame(dict(row=N,external=a,dist=distance[:,0],second=distance[:,1])).to_csv(root/'mapping.csv',index=False)
    out.to_csv(root/'extra.csv',index=False)
if __name__=='__main__':align(load_external())
