"""Download the Hosseiny et al. Zenodo workbook if it is absent and verify exact version."""
import hashlib, subprocess, pathlib
import openpyxl,pandas as pd,numpy as np
path=pathlib.Path('bed.xlsx')
if not path.exists():
 subprocess.run(['curl','-fLsS','--retry','3','https://zenodo.org/records/7641313/files/Hosseiny%20et%20al_Supplemental_Data_Tables.xlsx?download=1','-o',str(path)],check=True)
assert hashlib.sha256(path.read_bytes()).hexdigest()=='915448f4e8b44de7678d5b663192a757f35f1c6483708e2cf3dfe3db46009c9b'
w=openpyxl.load_workbook(path,read_only=True,data_only=True)
f=pd.DataFrame(w.worksheets[0].iter_rows(min_row=2,max_col=11,values_only=True),columns='idx id site W S Q d16 d50 d84 d90 qs'.split())
t=pd.DataFrame(w.worksheets[3].iter_rows(min_row=2,values_only=True),columns='sample obs Einstein WP WC Recking ANN'.split())
assert np.allclose(f.set_index('idx').qs.loc[t['sample']],t.obs)
assert len(f)==8117 and len(t)==1624
for c in t.columns[2:]:
 print(c,'zero',sum(t[c]==0),'ln MAE',np.log(t[c]/t.obs).abs().mean() if min(t[c])>0 else 'infinite')
f.to_csv('river.csv',index=False);t.to_csv('published.csv',index=False)
