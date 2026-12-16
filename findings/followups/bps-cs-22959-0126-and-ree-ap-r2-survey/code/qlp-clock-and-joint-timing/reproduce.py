"""Run from a SkyDex checkout. Outputs are written under a new results directory."""

import os, sys, shutil, subprocess, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np

base = Path(__file__).resolve().parent
source = base.parent / "gaia-epoch-orbit-and-rvs"
out = Path(tempfile.mkdtemp(prefix="bps-timing-", dir=Path.cwd()))
print("Results", out, flush=True)
tim = out / "timing"
orb = out / "orbit"
tim.mkdir()
orb.mkdir()
for f in base.glob("*.py"):
    shutil.copyfile(f, tim / f.name)
for k in "astro rv diagnose joint boot fetch".split():
    shutil.copyfile(source / (k + ".py"), orb / (k + ".py"))
for f in source.glob("t*.csv"):
    v, flux = np.loadtxt(f, delimiter=",").T
    np.savez(orb / (f.stem + ".npz"), v=v, f=flux)
os.environ.update(
    OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONUTF8="1", MPLBACKEND="Agg"
)


def run(k):
    print(k, flush=True)
    name, *args = k.split()
    subprocess.run(
        [sys.executable, name + ".py", *args],
        cwd=orb if name == "fetch" else tim,
        check=True,
    )


with ThreadPoolExecutor(2) as pool:
    gaia = pool.submit(run, "fetch")
    for k in [
        "qlp",
        "get",
        "eph",
        "phot",
        "phot --mean",
        "prep",
        "match",
        "earth",
        "mean",
        "direct",
        "bootTm",
        "stress",
        "alias",
    ]:
        run(k)
    gaia.result()
for k in ["combine", "profile_mass", "plot_tm"]:
    run(k)
