"""Prepare the plain-text reproducibility inputs."""
from pathlib import Path
import shutil,csv,json,os
import numpy as np
from measure import names,load,dist,evaluate
p=Path('.')
def copy(src,dst=None):shutil.copyfile(src,p/(dst or Path(src).name))
for file in Path('analysis').glob('angles*.csv'):copy(file)
for file in ['blocks.csv','combined.csv','combined_windows.csv','targeted.csv','joint.csv','targeted10.csv','joint10.csv','omissions.csv','mix_cv10.csv','mix_spin12.csv']:
 if Path('analysis/'+file).exists():copy('analysis/'+file)

for suffix,name in [('', 'target12'),('10','target10')]:
 if not (p/f'targeted{suffix}.csv').exists():continue
 x,t=load(name)
 assert len(t)==10001
 _,_,_,_,ks=evaluate(t,dist(x[:,:6])[0])
 subset=[]
 for j,variants in [(2,[2,6,7]),(5,[5,8,9])]:
  for h,case in zip(variants,['zero','predicted','reverse']):
   for s in range(ks[j]-20,ks[j]+21):
    row=dict(focus=names[j],pattern=case,index=s,time_Myr='%.11f'%t[s])
    for i,u in enumerate(names):
     it=h if j==i else i
     row['node_'+u]='%.11f'%(np.rad2deg(x[s,it,0])%360)
     row['peri_'+u]='%.11f'%(np.rad2deg(x[s,it,1])%360)
    subset.append(row)
 with open(p/f'fixed_window{suffix}.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=subset[0].keys(),lineterminator='\n');w.writeheader();w.writerows(subset)
