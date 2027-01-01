from sel import *
a=(u<=.23)&(v.m<1000)&(v.h/v['Hm0 deep']<=4)
A=np.log10(Q/np.sqrt(L/v.h))[a].values
x=r[a].values
B=np.log10((E2/np.sqrt(L/v.h))[a]).values
C=np.log10((np.exp(-5.8*r**.36)*S**(-.6)*np.where(D>3,.056,.33*m**.34)/np.sqrt(L/v.h))[a]).values
g=v.group[a].values
if __name__=='__main__':
 for k in [*np.unique(g),'all']:
  i=g==k if k!='all' else g!='X'
  print(k,sum(i),x[i].min(),x[i].max(),np.polyfit(x[i],A[i],1),np.mean((A[i]-B[i])**2)**.5,np.mean((A[i]-C[i])**2)**.5)
 print(pd.DataFrame(dict(x=x,A=A,B=B,C=C,g=g)).groupby(pd.cut(x,[0,.6,1,1.35,1.6,2,2.5,3,4]),observed=True).mean(numeric_only=True).round(3))
