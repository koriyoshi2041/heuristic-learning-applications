import requests,concurrent.futures as f,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
urls={x:'https://www.pmel.noaa.gov/tao/wwv/data/'+x for x in ['wwv.dat','wwv_west.dat','wwv_east.dat','t300.dat','t300_west.dat','t300_east.dat']}
urls['ersst.txt']='https://psl.noaa.gov/data/correlation/nina34.anom.data'
def get(item):
 k,url=item;p=Path('data')/k
 if not p.exists():
  r=requests.get(url,timeout=20)
  if r.status_code==200 and not '<html' in r.text.lower():p.write_bytes(r.content)
  else:print(k,r.status_code);return
 print(k,p.read_text()[:178])
if __name__=='__main__':
 with f.ThreadPoolExecutor(8) as pool:list(pool.map(get,urls.items()))
