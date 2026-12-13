import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import glob,re,pandas as pd
W='work/muse_gaiadr4alert'
U=pd.read_csv(f'{W}/unknown_objects_table.csv')
names=set()
for _,r in U.iterrows():
    names.add(str(r['name']))
    t=str(r.tns_mirror)
    for m in re.findall(r'(?:AT|SN) \d{4}[a-z]{2,4}',t): names.add(m.replace(' ',''))
    for m in re.findall(r'Gaia\d+[a-z]+',t): names.add(m)
lines=[f'Skydex read-only grep over skydex_repo/findings/*.md for {len(names)} alert/AT names, 2026-12-13']
hits=0
for f in sorted(glob.glob('skydex_repo/findings/*.md')):
    txt=open(f,errors='ignore').read()
    for n in sorted(names):
        if n in txt:
            lines.append(f'HIT {n} in {f}'); hits+=1
lines.append(f'total hits={hits} (AT names may appear as identifiers in unrelated findings; Gaia alert names are the discriminating terms)')
open(f'{W}/results/skydex_grep.txt','w').write(chr(10).join(lines)+chr(10))
print(chr(10).join(lines))
