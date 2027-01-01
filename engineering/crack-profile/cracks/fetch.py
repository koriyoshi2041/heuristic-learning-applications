"""Download byte ranges of the public ZIP on Zenodo. Verify decompression and CRC for every used entry."""
import subprocess,time,re,struct,zlib,hashlib,pathlib
from pathlib import Path
url='https://zenodo.org/records/18770146/files/CrackQuant.zip?download=1'
def get(l,h):
 f=Path('part.bin');hdr=Path('headers')
 for retry in range(4):
  p=subprocess.run(['curl','-fsSL','--max-time','40','--max-filesize','1100000','--range',str(l)+'-'+str(h),url,'-o',str(f),'-D',str(hdr)])
  if p.returncode==0 and f.stat().st_size==h-l+1 and ('bytes %d-%d/22897368334'%(l,h)) in hdr.read_text().lower():return f.read_bytes()
  time.sleep(8+retry*12)
 raise RuntimeError(l,h)
if not Path('z1').exists():Path('z1').write_bytes(get(22896368334,22897368333))
from listzip import a
Path('raw').mkdir(exist_ok=True)
for r in a:
 if not r.filename.endswith('/DICCrackWidth.csv'):continue
 name=r.filename.split('/')[-2];out=Path('raw',name+'.csv')
 if out.exists() and zlib.crc32(out.read_bytes())==r.CRC:continue
 data=get(r.header_offset,r.header_offset+r.compress_size+420)
 k=30+sum(struct.unpack_from('<HH',data,26))
 assert data[:4]==b'PK\x03\x04'
 buf=data[k:k+r.compress_size];raw=zlib.decompress(buf,-15) if r.compress_type==8 else buf
 assert zlib.crc32(raw)==r.CRC and len(raw)==r.file_size
 out.write_bytes(raw);print(name,flush=True);time.sleep(.85)
