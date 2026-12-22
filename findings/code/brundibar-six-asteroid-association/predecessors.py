"""Read the frozen AstDyS numbered close-pair table and extract pairs. Usage: python predecessors.py numb.near"""
import csv,hashlib,itertools,sys
from pathlib import Path
p=Path(sys.argv[1]);data=p.read_bytes()
assert hashlib.sha256(data).hexdigest()=='d744564d4e9293c4978408586bf8a00b1ae2bb28e51c704c04777e450a3a33d8','The source version differs. Treat a new version as a separate comparison.'
ids=['79354','194579','533837','541175','642334','824553']
r=[]
for j,l in enumerate(data.decode().splitlines(),start=1):
 if not l.strip() or l[0]=='%': continue
 v=l.split()
 if v[0] in ids and v[2] in ids:r.append([j]+v)
with open(Path(__file__).parent/'prior_pairs.csv','w') as out:
 w=csv.writer(out,lineterminator='\n')
 w.writerow('source_line id1 H1 id2 H2 sigma da_over_a de d_sin_i'.split());w.writerows(r)
assert {frozenset([x[1],x[3]]) for x in r}=={frozenset(x) for x in itertools.combinations(ids[:5],2)}
print('Ten pairs of the five, no test of the membership of the sixth. Do not equate sigma with our distance.')
