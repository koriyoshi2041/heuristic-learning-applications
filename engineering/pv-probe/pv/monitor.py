"""Process a UTF-8 minute log in chronological order. Standard library only.
Fields: time (ISO 8601), air_C, first_C, second_C, poa_Wm2, power_W.
Run: python3 monitor.py example.csv --rated 2400
"""
from collections import deque
from datetime import datetime, timedelta
import argparse, csv, math, sys
class Monitor:
    def __init__(self,rated=2400):
        self.rated=rated
        self.buffer=deque(maxlen=10)
        self.last=None
    def sample(self,time,air,first,second,poa,power):
        if self.last is not None and time-self.last!=timedelta(minutes=1):
            self.buffer.clear()
        self.last=time
        if not (-35<air<55 and -35<first<100 and -35<second<100 and 700<=poa<1600):
            self.buffer.clear()
            return None
        self.buffer.append((first-air,second-air,poa,power))
        if len(self.buffer)<10: return None
        one,two,g,p=zip(*self.buffer)
        for name,x,y in [('A',one,two),('B',two,one)]:
            if min(y)<15:continue
            alpha=sum(m*n for m,n in zip(x,y))/sum(n*n for n in y)
            if alpha<.5:
                q=sum(p)*1000/(self.rated*sum(g))
                hypothesis='check_power_channel' if not math.isfinite(q) else ('check_obstruction_and_output' if q<.5 else 'check_temperature_probe')
                return name,alpha,q,hypothesis
        return None
def run():
    cli=argparse.ArgumentParser()
    cli.add_argument('data')
    cli.add_argument('--rated',type=float,default=2400.)
    args=cli.parse_args()
    if not args.rated>0:cli.error('rated DC power must be positive')
    m=Monitor(args.rated)
    out=csv.writer(sys.stdout)
    out.writerow(['time','sensor','gain','normalized_power','inspect'])
    with open(args.data,encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            v=[float(r[k] or 'nan') for k in ['air_C','first_C','second_C','poa_Wm2','power_W']]
            outrow=m.sample(datetime.fromisoformat(r['time']),*v)
            if outrow:out.writerow([r['time'],*outrow])
if __name__=='__main__':run()
