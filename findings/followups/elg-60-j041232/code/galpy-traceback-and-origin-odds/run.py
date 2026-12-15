"""Rebuild the orbit samples, diagnostics and forecast in this directory."""
from pathlib import Path
import os, subprocess, sys
here = Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", MPLBACKEND="Agg")
for task in ["traceback_wd.py 600 601 600x 000 001", "stats.py", "compare.py", "forecast.py"]:
    subprocess.run([sys.executable, *task.split()], cwd=here, check=True)
