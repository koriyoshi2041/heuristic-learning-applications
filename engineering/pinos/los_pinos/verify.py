from glance import *
zh=zipfile.ZipFile('hyd.zip')
full=pd.concat([pd.read_csv(io.BytesIO(zh.read(k)),parse_dates=['datetime_utc']) for k in zh.namelist() if k.endswith('_ChannelAverageFloodData.csv') and '__MACOSX' not in k]).sort_values('datetime_utc')
