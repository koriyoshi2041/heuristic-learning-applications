from pathlib import Path
import subprocess,hashlib
def fetch(url,fp,check):
 if not Path(fp).exists():subprocess.run(['curl','--retry','3','-fsSL',url,'-o',fp],check=True)
 assert hashlib.sha256(Path(fp).read_bytes()).hexdigest()==check,fp
fetch('https://raw.githubusercontent.com/chrisleaman/py-wave-runup/6789370e90b7de61b214e613d2c4396908bec75a/py_wave_runup/models.py','models.py','455013688790f31599e47fd14108031cbda023af821bd6f71eb5000e1cf35139')
fetch('https://raw.githubusercontent.com/chrisleaman/py-wave-runup/6789370e90b7de61b214e613d2c4396908bec75a/py_wave_runup/datasets/power18.csv','power18.csv','4b0a4a206dc21320535810b3de0cafc384873909c146e6d116b2db9a607af6d0')
fetch('https://raw.githubusercontent.com/chrisleaman/py-wave-runup/6789370e90b7de61b214e613d2c4396908bec75a/py_wave_runup/datasets/beuzen18/lidar_runup_data_for_GP_training.csv','lidar_runup_data_for_GP_training.csv','d6d09a50538b7d5b6ef52ceb51c9267dc3669bf959f9cfd758efaddb19ce20eb')
