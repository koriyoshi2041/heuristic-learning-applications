"""Reusable Fanout coordinates. Coordinates are [direction,y,x] from Register/init1.json.
All sources start at t=0, including the downstream gate controls.
"""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
def _load(name):
 return json.loads((D/name).read_text())
def _transform(rows,origin,orientation):
 y0,x0=origin
 res=[]
 for d,y,x in rows:
  for _ in range(orientation%4):y,x=-x,y
  res.append([(d+orientation)%4,y0+y,x0+x])
 return res
def layout(outputs=2,origin=(0,0),orientation=0,probes=False):
 """The first entry is the sole variable input. Auxiliary and optional test probes follow."""
 if outputs==2:
  q=_load('probes650.json')
  rows=q['base']+q['outputs']
  extra=q['probes']
 elif outputs==4:
  q=_load('fan4-597.json')
  rows=q[2]+q[3]
  extra=_load('four-probes.json')['probes'] if probes else []
 else:raise ValueError(outputs)
 if probes:rows+=extra
 return _transform([[d,y+45,x+18]for d,y,x in rows],origin,orientation)
def ports(outputs=2,origin=(0,0),orientation=0,probes=False):
 """Return (read step, [[y,x], ...]) for the outgoing signals, not the reverse-direction probes."""
 steps=(821 if probes else 512)if outputs==2 else (_load('four-probes.json')['end']if probes else 1132)
 rows=layout(outputs,origin,orientation)[-outputs:]
 sensors=[]
 for d,y,x in rows:
  u,v=918,359
  for _ in range(d):u,v=-v,u
  sensors.append([y+round(u*steps/1636),x+round(v*steps/1636)])
 return steps,sensors
if __name__=='__main__':
 for k in (2,4):print(k,layout(k),ports(k))
