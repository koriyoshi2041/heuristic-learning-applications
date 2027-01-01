from pathlib import Path
import subprocess,hashlib
def fetch(url,fp,check):
 if not Path(fp).exists():subprocess.run(['curl','--retry','3','-fsSL',url,'-o',fp],check=True)
 assert hashlib.sha256(Path(fp).read_bytes()).hexdigest()==check,fp
fetch('https://overtopping-manual.com/assets/downloads/Database_20050101.xls','data.xls','15f01903a8575f834400de0a2d98582d595f61923faee64e478aeedccf00f16b')
fetch('https://backoffice.biblio.ugent.be/download/01JJXXYV3SB0NRKPP7B0RHG9P1/01JJXYDD613Z7029ERBFKPT5QD','new.pdf','2fb0ed2a2e69cd150b741572ec45879546aed670b98f39db7ac53272c8e78957')
import pandas as pd
pd.read_excel('data.xls',skiprows=[1]).to_csv('source.csv',index=False)
