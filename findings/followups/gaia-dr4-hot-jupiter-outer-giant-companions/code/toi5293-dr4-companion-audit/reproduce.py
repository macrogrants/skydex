import os,subprocess,sys,gzip,hashlib
from pathlib import Path
os.chdir(Path(__file__).resolve().parent);os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
for p in [Path('HD217107-epoch.csv')]+[Path('checks-1030/'+x+'-epoch.csv') for x in ['TOI5293A','TOI5293B','TOI5205']]:
 b=p.read_bytes();expected=Path(str(p)+'.receipt').read_text().splitlines()[-1];assert hashlib.sha256(b).hexdigest()==expected
for f in ['al_audit_1030.py','joint_inject_1030.py','history_1030.py','followup_1030.py','prospective_1130.py']:
 subprocess.run([sys.executable,f],check=True)
print('REPRODUCTION PASSED')
