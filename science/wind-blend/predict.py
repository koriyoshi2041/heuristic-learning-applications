"""d holds the climate and component-wise departures from that climate."""
def independent(d,weights):
 return d['climate']+sum(d[k]*w for k,w in weights.items())

def forecast(d,year):
 assert not (set(d)&{'E','X','R','A','C','F','now','lag14'})
 weights={'I':.49,'I12':.09,'G':.105,'P':.085,'H':.035}
 if year==2020:weights.update(V=.04,B=.04,N=.12,rotation=.02)
 else:weights.update(W=.03)
 return independent(d,weights)
