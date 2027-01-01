from dataset import *
def pieces(x):
    m,s,a,b,u,v,h,t=x.T
    p=np.clip
    oldwin=p((v-20)/25,0,1)-p((v-75)/30,0,1)
    dm=p((-0.1-(t-h*h))/1.4,0,1)
    # Excess fourth moment beyond the lower moment inequality.
    contrast=p(((1+a*a)/(3+b)-.35)/.09,-1,1)
    contrast2=p((a*a-b+.65)/1.1,-1,1)
    excessive=p((s-55)/15,0,1)
    return a,oldwin,dm,contrast,contrast2,excessive
def grid(x):
    a,win,dm,q,q2,extra=pieces(x)
    out={}
    for g in [0,.2,.4,.6]:
        for w in [0,.2,.4,.6]:
            for z in [-.1,0,.1,.2,.3]:
                out[g,w,z]=a+g*win+w*dm+z*q-.3*extra
    return out
def inspect():
    x=X[small]; y=Y[small];w=weights(y)
    rows=[]
    for k,s in grid(x).items():
        p,r,t=precision_recall_curve(y,s,sample_weight=w)
        v=2*p[:-1]*r[:-1]/(p[:-1]+r[:-1]+1e-10)
        j=np.argmax(v)
        rows.append((*k,average_precision_score(y,s,sample_weight=w),t[j],v[j]))
    d=pd.DataFrame(rows,columns=['w','dm','q','ap','cut','f1'])
    d.to_csv('shape.csv',index=False)
    print(d.sort_values(['ap'],ascending=False).head(14))
    print(d.sort_values(['f1'],ascending=False).head(10))
if __name__=='__main__':inspect()
