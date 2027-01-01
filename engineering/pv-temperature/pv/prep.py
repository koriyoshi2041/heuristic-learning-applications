from pathlib import Path
import hashlib,numpy as np,zipfile,pyarrow as pa,pyarrow.csv as csv
pa.set_cpu_count(2)
def pack():
    raw={}
    for i in [4,5,6,7,2,3,9]:
        name=f'SSRC{i:02d}.zip'
        print(name,hashlib.sha256(Path(name).read_bytes()).hexdigest(),flush=True)
        with zipfile.ZipFile(name) as z:
            assert len(z.namelist())==1
            with z.open(z.namelist()[0]) as f:
                data=csv.read_csv(f,convert_options=csv.ConvertOptions(column_types={'Timestamp EST':pa.timestamp('s',tz='UTC')}))
        ts=data.column(0).to_numpy().astype('datetime64[m]')-np.timedelta64(5,'h')
        if not raw:
            print(ts[0],ts[-1],np.unique(np.diff(ts),return_counts=True))
            raw['date']=ts
        assert np.array_equal(ts,raw['date'])
        for col in data.column_names[1:]:
            raw[col]=data[col].to_numpy().astype('float32')
        del data
        if i==7: np.savez('fixed.npz',**raw)
    np.savez('panels.npz',**raw)
if __name__=='__main__':pack()
