import io,zipfile,pandas as pd,numpy as np
z=zipfile.ZipFile('selected.zip')
p=pd.read_csv(io.BytesIO(z.read('codeWRR-review/data-pinos-2018-2024-full-3Pa.csv')))
e=pd.read_csv(io.BytesIO(z.read('codeWRR-review/eshtemoa/dat.txt')),sep='\t',parse_dates=['time'])
