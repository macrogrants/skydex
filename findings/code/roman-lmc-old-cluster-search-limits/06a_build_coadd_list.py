import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_oldclusters")
k = pd.read_csv(os.path.join(OUT, "candidates_known.csv")).reset_index(drop=True)
a = pd.read_csv(os.path.join(OUT, "candidates_cells_preview.csv"))
conf = pd.read_csv(os.path.join(OUT, "confirm_d1.csv"))
k["cell"] = a.cell.values
k["orig_idx"] = range(len(k))
# frozen pixel rule: full coadds for groups passing catalogue+date-B checks, plus top-3 known positive controls; previews cover all merged groups
pass_idx = conf[(conf.known120 == False) & (conf.d1_confirm_pass == True)].idx.tolist()
sel = k.loc[sorted(set([0, 1, 2] + [int(x) for x in pass_idx]))].copy()
sel.to_csv(os.path.join(OUT, "candidates_cells_coadd.csv"), index=False)
print("coadd groups", len(sel), "cells", int(sel.cell.nunique()), "orig_idx", sel.orig_idx.tolist())
