from pathlib import Path
import subprocess,hashlib
def fetch(url,fp,check):
 if not Path(fp).exists():subprocess.run(['curl','--retry','3','-fsSL',url,'-o',fp],check=True)
 assert hashlib.sha256(Path(fp).read_bytes()).hexdigest()==check,fp
fetch('https://www.envidat.ch/dataset/0387b6bb-a4f8-4e0d-87e0-6eff063422bd/resource/94f81288-de72-4562-8ee0-e748208a280c/download/erlenbach-27-years-bedload-data.zip','1.zip','6059b1b80203049554b1a880be81174b4355b321a8b4980f9a889a77070c8be5')
from zipfile import ZipFile
with ZipFile('1.zip') as z:z.extractall('.')
