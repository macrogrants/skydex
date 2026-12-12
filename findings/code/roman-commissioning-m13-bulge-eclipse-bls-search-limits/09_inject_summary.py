"""Summarise eclipse injections: recovery vs period/depth/duty and stage fails."""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def main():
    frames = []
    for f in sorted(glob.glob(os.path.join(ROOT, "work/muse_eclipse/results/inj_*.csv"))):
        # skip summary outputs if any share prefix pattern with different name
        if "cells" in f or "summary" in f:
            continue
        frames.append(pd.read_csv(f))
    if not frames:
        print("no injections yet"); return
    d = pd.concat(frames, ignore_index=True)
    d["harmonic"] = ((d["stage"] == "pass") & (d["period_match"] == 2.0)).astype(int)
    d["pass_any"] = (d["stage"] == "pass").astype(int)
    cells = (d.groupby(["src", "P_inj", "depth_inj", "duty_inj"])
             .agg(n=("recovered", "size"), rec=("recovered", "mean"), harm=("harmonic", "mean"),
                  pass_any=("pass_any", "mean")).reset_index())
    cells.to_csv(os.path.join(ROOT, "work/muse_eclipse/results/injection_cells.csv"), index=False)
    print(cells.to_string())
    print("\nstage counts:")
    print(d.groupby(["src", "stage"]).size().to_string())
    print("\nby depth (pooled):")
    print(d.groupby(["src", "depth_inj"])[["recovered", "pass_any"]].mean().to_string())
    print("\nby period (pooled):")
    print(d.groupby(["src", "P_inj"])[["recovered", "pass_any"]].mean().to_string())
    with open(os.path.join(ROOT, "work/muse_eclipse/results/injection_summary.txt"), "w") as f:
        f.write(cells.to_string() + "\n\nstage counts:\n" + d.groupby(["src", "stage"]).size().to_string() + "\n")


if __name__ == "__main__":
    main()
