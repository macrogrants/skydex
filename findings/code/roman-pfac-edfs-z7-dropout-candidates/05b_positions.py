"""Control position lists for the forced photometry, per program:
  blank : random positions uniform over the unique area (4800 x 4800 px) of all cells of the program, not avoiding sources: used for the
          covered area, the empirical depth per filter and as the noise realisations of the injection test
  faint : random master sources seeded in a filter other than the reference red filter (catalogue S/N 5-40 there), used to calibrate the
          probability that a reference-filter visit catalogue contains a source as a function of its pixel-level S/N in that coadd
usage: 05b_positions.py <prog> <n_blank> <n_faint> [ref filter=f158]
outputs: work/highz/presel/<prog>_blank.csv, work/highz/presel/<prog>_faint.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
prog, nb, nf = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ref = sys.argv[4] if len(sys.argv) > 4 else "f158"
rng = np.random.default_rng(int(prog) * 7 + 1)
M = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob("work/highz/master/%s_*.parquet" % prog))], ignore_index=True)
# cells drawn uniformly from every cell of the program that has a catalogue (so the blank sample also measures the covered area:
# each cell stands for its unique 4800 x 4800 px = 0.005378 deg2)
sys.path.insert(0, "code/highz"); import cellwcs
allcells = np.array(sorted(cellwcs.cells(prog).index))     # family-L cells only (see cellwcs.py)
M = M[M.cell.isin(allcells)].reset_index(drop=True)
cells = rng.choice(allcells, size=nb)
B = pd.DataFrame(dict(cid=["B%s_%05d" % (prog, i) for i in range(nb)], prog=prog, cell=cells, x=rng.uniform(100, 4900, nb), y=rng.uniform(100, 4900, nb)))
B.to_csv("work/highz/presel/%s_blank.csv" % prog, index=False)
# faint sample: seeded (catalogue S/N >= 5 in a visit) in a filter OTHER than the reference one, and faint there (stack S/N 5-40), so that
# membership does not depend on the reference filter's catalogues
others = [c[5:] for c in M.columns if c.startswith("nsn5_") and c[5:] != ref]
seed_other = np.zeros(len(M), bool)
for o in others:
    so = (M["f2_" + o] / M["e2_" + o]).to_numpy()
    seed_other |= (M["nsn5_" + o].to_numpy() >= 1) & (so >= 5) & (so <= 40)
F = M[seed_other & (M.get("ncov_" + ref, 0) >= 1)]
F = F.sample(min(nf, len(F)), random_state=int(prog)).reset_index(drop=True)
F.insert(0, "cid", ["F%s_%05d" % (prog, i) for i in range(len(F))]); F[["cid", "prog", "cell", "x", "y", "ra", "dec"]].to_csv("work/highz/presel/%s_faint.csv" % prog, index=False)
print(prog, "blank", len(B), "in", B.cell.nunique(), "of", len(allcells), "cells; faint", len(F))
