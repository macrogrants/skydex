"""Run from a SkyDex checkout. All new files go to a fresh results directory."""

import os, sys, tempfile, subprocess, shutil
from pathlib import Path

src = Path(__file__).resolve().parent
parent = src.parents[4] / "findings" / "code" / "elg-65-j181010"
out = Path(tempfile.mkdtemp(prefix="elg65-", dir=Path.cwd()))
print("Results directory", out, flush=True)
for f in src.iterdir():
    if f.suffix in {".csv", ".py"}:
        shutil.copy(f, out)
for name in ["elg65_bundle.json", "verify_elg65.py", "results.json"]:
    shutil.copy(parent / name, out)
os.chdir(out)
os.environ.update(
    OPENBLAS_NUM_THREADS="1",
    MKL_NUM_THREADS="1",
    OMP_NUM_THREADS="1",
    MPLBACKEND="Agg",
    PYTHONUTF8="1",
)


def run(tasks):
    for task in tasks.split():
        print(task, flush=True)
        with open(task + ".log", "w", encoding="utf8") as f:
            subprocess.run([sys.executable, "-u", task + ".py"], stdout=f, check=True)


if "--fetch" in sys.argv:
    run("download ctrlget meta field kmt reduce65")
if "--author" in sys.argv:
    run("verify_elg65")
run("paper astro controls phys weights chrom offset")
if "--sample" in sys.argv:
    run("nested repeat compact")
run("plot")
import pandas as pd

x = pd.read_csv("color.csv")
print(
    x[(x.mass.isin([0, 1.15, 1.5, 2.5, 3])) & (x.kind != "moving")][
        ["mode", "kind", "M", "delta", "fs", "blend", "muhel", "pahel"]
    ]
    .round(3)
    .to_string(index=False)
)
print(
    pd.read_csv("quantiles.csv")
    .query("quantity == 'M'")
    .round(3)
    .to_string(index=False)
)
