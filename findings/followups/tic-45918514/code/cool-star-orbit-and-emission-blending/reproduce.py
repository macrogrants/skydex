"""Offline run with NumPy, SciPy, Astropy, pandas, Matplotlib and Pillow."""

from pathlib import Path
import os, sys, tempfile, shutil, subprocess

src = Path(__file__).resolve().parent
out = Path.cwd() / "hen349-results"
out.mkdir(exist_ok=True)
for k in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]:
    os.environ[k] = "1"
os.environ["PYTHONUTF8"] = "1"
with tempfile.TemporaryDirectory() as folder:
    work = Path(folder)
    for item in src.iterdir():
        if item.suffix in (".csv", ".py") and item.name != "rv.csv":
            shutil.copyfile(item, work / item.name)
    with (out / "results.txt").open("w", encoding="utf8") as log:
        for name in ["orbit", "phot", "physics", "checks", "plot"]:
            print("Running", name, flush=True)
            print(name, file=log, flush=True)
            subprocess.run(
                [sys.executable, "-s", name + ".py"], cwd=work, stdout=log, check=True
            )
    for item in ["orbit.webp", "control.webp", "rv.csv"]:
        shutil.copyfile(work / item, out / item)
print("Products written to", out)
