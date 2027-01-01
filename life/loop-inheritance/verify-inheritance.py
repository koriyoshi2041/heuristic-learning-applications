"""Local, exact checks for the infinite chain and comb under Golly's Langtons-Loops rule."""
import re
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
tree=np.array([[int(k) for k in row.split()[1:]] for row in (root/'Langtons-Loops.rule').read_text().split('num_nodes=222')[1].split('@COLORS')[0].strip().splitlines()])
seed=np.zeros((10,15),np.uint8)
for y,row in enumerate((root/'Langtons-Loops.rle').read_text().split('rule = Langtons-Loops')[1].replace('\n','').split('$')):
    x=0
    for num,sym in re.findall(r'(\d*)([A-G.])',row):
        n=int(num or 1);seed[y,x:x+n]=0 if sym=='.' else ord(sym)-64;x+=n
c,n,e,s,w=np.indices([8]*5).reshape(5,-1)
lut=221
for v in [s,e,w,n,c]:lut=tree[lut,v]
lut=lut.astype(np.uint8)
def evolve(a):
    c=a.astype(np.int32)
    v=(c[1:-1,1:-1]<<12)+(c[:-2,1:-1]<<9)+(c[1:-1,2:]<<6)+(c[2:,1:-1]<<3)+c[1:-1,:-2]
    b=np.zeros_like(a);b[1:-1,1:-1]=lut[v]
    return b
def shift(a):
    assert not a[:,-11:].any()
    return np.roll(a,11,1)
def same(a,b):
    if not np.array_equal(a,b):
        ii,jj=np.nonzero(a!=b)
        raise AssertionError([(i-Y,j-X,a[i,j],b[i,j]) for i,j in zip(ii[:4],jj[:4])])
def path():
    for i in range(8,1,-1):yield 8,i
    for i in range(8,1,-1):yield i,1
    for i in range(1,8):yield 1,i
    for i in range(1,8):yield i,8
def variant(m):
    a=seed.copy()
    tape=''.join(('701' if i<6 else '401')+('1' if i==m-1 else '') for i in range(8))+'111'
    for (y,x),c in zip(path(),tape):a[y,x]=int(c)
    assert np.sum(a!=0)==86
    if m==8:same(a,seed)
    return a
def trial(m):
    f=np.zeros((120,66),np.uint8);f[Y:Y+10,X:X+15]=variant(m)
    F=[f]
    for _ in range(151):F.append(evolve(F[-1]))
    for a in F:
        assert not a[:,:X].any() and not a[:,X+26:].any() and not a[:Y-7].any() and not a[Y+10:].any()
    r=F[-1].copy();r[:,X+11:]=0
    same(F[-1],r+shift(F[0]))
    R=[r]
    for j in range(160):R.append(evolve(R[-1]))
    for j,a in enumerate(R):
        assert not a[:,:X].any() and not a[:,X+11:].any()
        if m==4:
            same(a,r)
        else:
            z=np.zeros_like(a);z[Y:Y+10]=R[min(4,j)][Y:Y+10]
            h=7+(j+1)//2
            z[Y-h,X+8]=1+j%2
            z[Y-h+1:Y,X+7:X+10]=[2,7,2]
            same(z,a)
    # The daughter can touch the preceding residue, so measure the whole pair
    # rather than assuming an isolated mother's entire trajectory repeats.
    pair=r+shift(F[0]); diffs=[]
    for j in range(151):
        same(pair[:,:X+11],R[j][:,:X+11])
        prev=R[j]+shift(F[j])
        for y,x in zip(*np.nonzero(pair!=prev)):
            diffs.append((j,int(x)-X,int(y)-Y,int(pair[y,x]),int(prev[y,x])))
        pair=evolve(pair)
    same(pair,R[151]+shift(F[151]))
    print("Intermediate interactions",diffs)
    if m==4: assert not diffs
    if m==6: assert len(diffs)==10
    for j in range(7):
        same(evolve(R[151+j]+shift(R[j])),R[152+j]+shift(R[j+1]))
    print('Verified',m,'split, isolated residues, all 151 moving seams and seven base-age seams.')
X=5;Y=103
if __name__=='__main__':
    for m in [4,6]:trial(m)
