from pathlib import Path
import subprocess,os,csv
os.chdir(Path(__file__).parent)
os.environ['TMPDIR']=os.getcwd()
a=list(csv.DictReader(open('dual.csv')))+list(csv.DictReader(open('jitter.csv')))
base=Path('race.cpp').read_text().split('int main()')[0]
with open('dense.csv','w') as f:
 f.write('hz,seed,mode,friction,distance\n')
 f.flush()
 for hz in [180,360]:
    s=base.replace('Hz=180',f'Hz={hz}')+'int main(){\n'
    for r in a:
       dna=','.join(r['g'+str(i)] for i in range(13))
       s+=f'{{DNA d={{{dna}}};for(int j=9;j<=90;j++)printf("{hz},{r["seed"]},{r["fitness"]},%.2f,%.9f\\n",j/100.,run(d,j/100.));}}\n'
    Path('dense.cpp').write_text(s+'}\n')
    subprocess.run(['clang++','-std=c++17','-O3','-fno-modules','-o','dense','dense.cpp'],check=True)
    subprocess.run(['./dense'],stdout=f,check=True)
    Path('dense').unlink();Path('dense.cpp').unlink()
