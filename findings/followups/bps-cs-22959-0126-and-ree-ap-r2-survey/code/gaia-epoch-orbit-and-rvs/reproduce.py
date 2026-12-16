import os, sys, subprocess
from pathlib import Path

root = Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONUTF8="1")
import numpy as np
for f in root.glob("t*.csv"):
    v, flux = np.loadtxt(f, delimiter=",").T
    np.savez(f.with_suffix(".npz"), v=v, f=flux)
for k in "fetch astro boot rv diagnose joint physical plot".split():
    print(k, flush=True)
    subprocess.run([sys.executable, k + ".py"], cwd=root, check=True)
