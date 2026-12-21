"""Recompute the model grid, sensitivity, figure and compact interactive comparison."""

from pathlib import Path
import argparse, sys, os, subprocess, shutil
import numpy as np
import pandas as pd
from astropy.time import Time

code = Path(__file__).resolve().parent
prior = code.parent / "multiband-fade-and-dust-models"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--work-dir", type=Path, default=Path("dust-work"))
args = parser.parse_args()
work = args.work_dir.resolve()
if work in (code, prior, code / "filters"):
    parser.error("Use a dedicated output directory")
work.mkdir(parents=True, exist_ok=True)
for file in (code / "filters").glob("*.txt"):
    shutil.copyfile(file, work / file.name)
dates = pd.read_csv(prior / "irac1.csv").mjd.values
np.savez(work / "temporal1.npz", year=Time(dates, format="mjd").decimalyear)
env = dict(os.environ, PYTHONPATH=str(prior), PYTHONDONTWRITEBYTECODE="1")
for module in ["dust", "equilibrium", "redtest", "limits", "figures", "explore"]:
    print("Running", module, flush=True)
    with (work / (module + ".log")).open("w") as out:
        subprocess.run(
            [sys.executable, str(code / (module + ".py"))],
            env=env,
            stdout=out,
            cwd=work,
            check=True,
        )
