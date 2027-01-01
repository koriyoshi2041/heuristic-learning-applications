from concurrent.futures import ThreadPoolExecutor
import subprocess, pathlib,sys
sha='96a40ee82bbe25f580f186f2ac99368e8a2e42bf'
def download(i):
    dest=f'SSRC{i:02d}.zip'
    if pathlib.Path(dest).exists() and subprocess.run(['unzip','-tq',dest]).returncode==0: return
    for tag in [sha,'main']:
        u=f'https://raw.githubusercontent.com/epri-dev/PV-Subhourly-Clipping/{tag}/{dest}'
        if subprocess.run(['curl','-fLsS','--max-time','100','--retry','1',u,'-o',dest]).returncode==0 and subprocess.run(['unzip','-tq',dest]).returncode==0: return
    raise RuntimeError(dest)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as p: list(p.map(download,[int(i) for i in sys.argv[1:]] or [4,5,6,7,8,9,10,2,3]))
