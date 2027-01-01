from common import *
def rawfour(z,n):
    a,b,s,k=z.T
    u=np.rint(n*a)
    a=u/n
    v=np.rint((a*a+b*b)*n)
    b=np.sqrt(v/n-a*a)
    t=n*(a**3+3*a*b*b+s*b**3)
    w=u+6*np.rint((t-u)/6)
    tt=n*((k+3)*b**4+4*a*w/n-6*a*a*v/n+3*a**4)
    # For any integer x, x^3-x is divisible by 6 and x^4-x^2 by 12.
    q=v+12*np.rint((tt-v)/12)
    return u,v,w,q,tt-q,t-w
def residue(z,n):
    a,b,s,k=z.T
    upper=(255-a)/b;lower=-a/b
    gap=np.maximum(k+2-s*s,1e-8)
    H=[]
    def add(r):H.append(np.sign(r)*np.log1p(abs(r)))
    for u in [upper,lower]:
        add(u)
        mass=n/(1+u*u+(u*u-s*u-1)**2/gap)
        add(mass)
        add(mass/n)
        add(u**2/n);add(u**3/(n*np.maximum(abs(s),.05)));add(u**4/(n*(k+3)))
    add(gap)
    add(gap/(1+s*s))
    add(s/np.sqrt(k+3))
    add((1+s*s)/(k+3))
    add((s-np.sqrt(s**2+4))/2-lower)
    add(upper-(s+np.sqrt(s**2+4))/2)
    # Removing known extrema reveals the background shape beneath the folded pulse.
    for lo,hi in [(0,1),(1,0),(1,1)]:
        N=n-hi-lo
        a0=-(hi*upper+lo*lower)/N
        b0=(n-hi*upper**2-lo*lower**2)/N
        s0=(n*s-hi*upper**3-lo*lower**3)/N
        k0=(n*(k+3)-hi*upper**4-lo*lower**4)/N
        v=np.maximum(b0-a0**2,1e-8)
        g=(s0-3*b0*a0+2*a0**3)/v**1.5
        t=(k0-4*a0*s0+6*a0*a0*b0-3*a0**4)/v**2-3
        add(g);add(t);add(g-s);add(t-k);add(t+2-g*g)
        add(g/np.sqrt(np.maximum(t+3,1e-8)))
    # Infer a limiting three-point distribution on 0, c, 255 using the first three moments.
    A=a/255;B=(b*b+a*a)/255**2;C=(s*b**3+3*b*b*a+a**3)/255**3;D=((k+3)*b**4+4*s*b**3*a+6*a*a*b*b+a**4)/255**4
    c=np.where(A-B<1e-8,.5,np.clip((B-C)/np.maximum(A-B,1e-10),1e-6,1-1e-6))
    mid=(A-B)/(c*(1-c))
    top=A-mid*c
    add(n*top);add(n*mid);add(n*(1-top-mid));add(c)
    add((top+mid*c**4-D)*255**4/b**4)
    add((A-B)*(C-D)-(B-C)**2)
    add(-np.log(c))
    add(b*b/(255-a)/a)
    add(A);add(n*B);add(n*C);add(n*D);add(v)
    return np.column_stack(H)
def features(x):
    a=residue(x[:,:4],128);b=residue(x[:,4:],1196)
    return np.column_stack([x,a,b])
if __name__=='__main__':
    tr,va,_=split(511683)
    for ix,n in [(0,128),(4,1196)]:
        z=X[tr,ix:ix+4]
        u,v,w,q,r,t=rawfour(z,n)
        print(n,'S3',np.quantile(abs(t),[.5,.9,.99,1]).round(5),'S4',np.quantile(abs(r),[.5,.9,.99,1]).round(4))
        b=residue(z,n)
        print('n x features',b.shape,'below one-extreme mass',[(np.expm1(b[:,i])<.99999).sum() for i in [1,7]])
        for p in [2,3,5,7,11,13]:
            mask=((u%p==0)&(v%p**2==0)&(w%p**3==0))
            print(p,mask.sum(),y[tr][mask].sum())
