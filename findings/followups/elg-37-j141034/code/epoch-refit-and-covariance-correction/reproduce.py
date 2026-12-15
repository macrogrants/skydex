'Run the offline analysis in this folder. No nssvet installation required.'
from pathlib import Path
import os, subprocess, sys
folder = Path(__file__).resolve().parent
os.environ.update(MPLBACKEND='Agg', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
for task in ['run','order','diagnostics','other','light','visualize']:
    print(task,flush=True)
    subprocess.run([sys.executable, '-E', task+'.py'], cwd=folder, check=True)
