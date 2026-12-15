import os, sys, subprocess
from pathlib import Path

root = Path(__file__).resolve().parent
os.environ.update(
    OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", MPLBACKEND="Agg", PYTHONUTF8="1"
)
tasks = "data61 astro photo controls joint space gp stress report".split()
if "--nested" in sys.argv or any(
    not (root / f"{mode}{sign}.npz").exists()
    for mode in ["parent", "fresh"]
    for sign in [-1, 1]
):
    tasks.append("nested")
for name in tasks + ["post", "plot"]:
    print("Running", name, flush=True)
    subprocess.run([sys.executable, name + ".py"], cwd=root, check=True)
