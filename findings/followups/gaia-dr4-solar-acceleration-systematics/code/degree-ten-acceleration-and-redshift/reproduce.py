"""Offline diagnostics or full public archive reduction from a fresh extraction."""

import os, sys, subprocess
from pathlib import Path

import tempfile, shutil
base = Path(__file__).resolve().parent
out = Path(tempfile.mkdtemp(prefix="gaia-audit-", dir=Path.cwd()))
print("Results directory", out, flush=True)
for f in base.iterdir():
    if f.suffix in (".py",".csv",".txt"):
        shutil.copy(f, out)
maps = out / "findings"
maps.mkdir()
for parent in ['gaia-dr4-solar-acceleration-systematics', 'gaia-dr4-quadrupole-sgwb-shear-systematics']:
    for f in (base.parents[4]/"findings"/"code"/parent).glob("cells*.csv"):
        shutil.copy(f, maps)
os.chdir(out)
os.environ.update(
    MKL_NUM_THREADS="5", OPENBLAS_NUM_THREADS="5", PYTHONUTF8="1", MPLBACKEND="Agg"
)


def run(seq):
    for k in seq.split():
        print(k, flush=True)
        with open(k + ".log", "w", encoding="utf8") as f:
            subprocess.run([sys.executable, "-u", k + ".py"], stdout=f, check=True)


if "--full" in sys.argv:
    run("download full regions pairs desiget desi")
from math import hypot
from scipy.stats import chi2
print("Parent slope norm, nominal p", hypot(.03,-.44,.47), chi2.sf(9.9,3))
run("response basis decomp contrast plot")
run("noise")
