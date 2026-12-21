"""Offline run: Python 3.10+, numpy>=2, scipy, pandas, matplotlib, pillow."""

import os, sys, tempfile, shutil, subprocess
from pathlib import Path

src = Path(__file__).resolve().parent
out = Path.cwd() / "tic17564322-results"
out.mkdir(exist_ok=True)
for var in ("MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"
os.environ["PYTHONUTF8"] = "1"
with tempfile.TemporaryDirectory() as folder:
    work = Path(folder)
    for item in src.iterdir():
        if item.suffix in (".csv", ".py"):
            shutil.copyfile(item, work / item.name)
    with (out / "results.txt").open("w", encoding="utf8") as log:
        for step in ("dynamics", "light", "lamost", "rvs", "plot"):
            print("Running", step, flush=True)
            print(step, file=log, flush=True)
            subprocess.run(
                [sys.executable, "-s", step + ".py"], cwd=work, stdout=log, check=True
            )
    for fig in ("orbit.webp", "velocities.webp"):
        shutil.copyfile(work / fig, out / fig)
print("Results in", out)
