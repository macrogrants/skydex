"""Rebuild this RV audit using the retained numerical observations; no network necessary."""
import os,sys,subprocess,json
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
for f in ['toi4201_rv_0930.py','rv_injection_1000.py','rv_global_1000.py','nss_geometry_1000.py','verify_direct.py','astrom_0730.py','toi4201_joint_1100.py','toi4201_rvs_1130.py']:
 subprocess.run([sys.executable,f],check=True)
r=json.load(open('checks-1000/rv-global-results.json'));assert r['blind']['n']==952;assert 12<r['blind']['period']<16
if '--refit' in sys.argv:
 subprocess.run([sys.executable,'toi4201_refit_1030.py'],check=True)
 subprocess.run([sys.executable,'toi4201_joint_1100.py'],check=True)
print('ALL REPRODUCTION CHECKS PASSED')
