from pathlib import Path
import csv,os,subprocess
os.chdir(Path(__file__).parent)
os.environ['TMPDIR']=os.getcwd()
r=next(r for r in csv.DictReader(open('dual.csv')) if r['fitness']=='min' and r['seed']=='20270104')
g=','.join(r['g'+str(i)] for i in range(13))
src=Path('race.cpp').read_text().split('int main()')[0].replace('double friction,ostream*','double friction,double pre,ostream*').replace('double normal=max(0.,-v[i].y);','double normal=max(0.,-v[i].y);double mu=s<0?pre:friction;').replace('friction*normal','mu*normal')
with open('surface_swap.csv','w') as f:
 f.write('hz,rest,run,distance\n')
 for hz in [180,360,720]:
    code=src.replace('Hz=180',f'Hz={hz}')+'int main(){DNA d={'+g+'};for(int pre:{9,20,21,22,90})for(int active:{9,20,21,22,90})printf("%d,%.2f,%.2f,%.9f\\n",Hz,pre/100.,active/100.,run(d,active/100.,pre/100.));}'
    Path('swap.cpp').write_text(code)
    subprocess.run(['clang++','-std=c++17','-O3','-fno-modules','-o','swap','swap.cpp'],check=True)
    f.write(subprocess.check_output(['./swap']).decode())
    Path('swap.cpp').unlink();Path('swap').unlink()
