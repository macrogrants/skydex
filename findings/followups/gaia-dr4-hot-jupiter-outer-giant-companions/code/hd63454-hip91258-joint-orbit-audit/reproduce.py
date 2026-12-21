"""Recheck archived physical profiles and run independent blind benchmark.
Run from any working directory. --refit additionally repeats seeded bounded mass search, sensitivity and competing models.
"""
import os,sys,subprocess,pathlib,json
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
os.chdir(pathlib.Path(__file__).resolve().parent)
os.environ['OPENBLAS_NUM_THREADS']='1'
def run(name):subprocess.run([sys.executable,name],check=True)
run('fetch_inputs.py');run('hipcov_0800.py')
import joint_0800 as k,joint_0730 as j
for n in ['HD63454','HIP91258']:
 c=k.prepare(n);rows=json.load(open(n+'-mass-profile-0800.json'))
 for r in rows:
  res=c['proj']@(c['y']-j.pred(np.array(r['z']),r['P'],c));assert abs(res@res-r['chi'])<1e-5
 print(n,'replayed',len(rows),'mass-profile rows')
run('control_0800.py')
if '--refit' in sys.argv:
 run('joint_0800.py');run('audit_0800.py');run('activity_0800.py');run('competing_0800.py');run('astrom_0730.py')
