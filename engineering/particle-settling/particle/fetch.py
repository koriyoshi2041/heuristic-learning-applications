import zipfile,subprocess,os,zlib,io
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
URL='https://zenodo.org/records/15088431/files/1_settling_data.zip?download=1'
if not Path('tail.bin').exists(): subprocess.run(['curl','-fsSL','-r','953849000-953914562',URL,'-o','tail.bin'],check=True)
z=zipfile.ZipFile('tail.bin')
def get(name):
    n='1_settling_data/'+name
    i=z.getinfo(n+'_mean.csv')
    j=z.getinfo(n+'_per_frame.csv')
    if all(Path(Path(src.filename).name).exists() and zlib.crc32(Path(Path(src.filename).name).read_bytes())==src.CRC for src in [i,j]):return
    offset=i.header_offset+953849000
    end=j.header_offset+953849000+30+len(j.filename)+j.compress_size
    if Path('tires.zip').exists() and os.path.getsize('tires.zip')>=end:
        with open('tires.zip','rb') as f:
            f.seek(offset);buf=f.read(end-offset)
    else:
        buf=subprocess.check_output(['curl','-fsSL','--retry','2','-r',f'{offset}-{end-1}',URL])
    for src in [i,j]:
        start=src.header_offset-i.header_offset+30+len(src.filename)
        data=zlib.decompress(buf[start:start+src.compress_size],-15)
        assert zlib.crc32(data)==src.CRC
        Path(Path(src.filename).name).write_bytes(data)
    print(name)
with ThreadPoolExecutor(1) as pool:list(pool.map(get,[s+'_rho'+r for s in ['Road_simulator','Tunnel'] for r in ['16to17','17to18']]))
