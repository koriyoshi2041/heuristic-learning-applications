"""Only stage protocol and metadata are read during --forecast."""
from pathlib import Path
import hashlib,os,subprocess
import pandas as pd,numpy as np
def sheet(labels):
    f=Path(os.getenv('LI_FILE','li.xlsx'))
    if not f.is_file():
        subprocess.run(['curl','-fLsS','--retry','3','https://ndownloader.figshare.com/files/40551113','-o',str(f)],check=True)
    assert hashlib.sha256(f.read_bytes()).hexdigest()=='fe8fd689711eacf3bdb91cc3b3253f2f815af0f1859b57cdc2f80d3f91a4b42b'
    d=pd.read_excel(f,sheet_name=1,usecols='A:E' if labels else 'A:D').dropna(subset=['Run'])
    d.columns=['case','limb','minutes','Q']+(['obs'] if labels else [])
    if labels:d.obs=d.obs/60
    d['ord']=d.groupby(['case','limb','Q']).cumcount()
    return d
