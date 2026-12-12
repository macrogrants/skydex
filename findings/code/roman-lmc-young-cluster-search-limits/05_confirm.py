import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_lmcclusters")
cand = pd.read_csv(os.path.join(OUT, "candidates_known.csv")).reset_index(drop=True)

def stats(df, label):
    out = {}
    tree_all = cKDTree(np.column_stack([df.xi, df.eta]))
    bright = df[df.mag <= 20.5]
    tree_br = cKDTree(np.column_stack([bright.xi, bright.eta]))
    for ch, tree in [("A", tree_all), ("B", tree_br)]:
        vals = []
        for _, r in cand.iterrows():
            R = float(r.R_arcsec)
            nin = len(tree.query_ball_point([r.xi, r.eta], R))
            nann = len(tree.query_ball_point([r.xi, r.eta], 3*R)) - len(tree.query_ball_point([r.xi, r.eta], 1.5*R))
            area_ratio = (np.pi*R*R) / (np.pi*((3*R)**2-(1.5*R)**2))
            B = nann * area_ratio; E = nin - B
            S = E / np.sqrt(max(B*(1+area_ratio), 1e-9))
            vals.append((nin, nann, B, E, S))
        out[ch] = vals
        print(label, ch, "done", flush=True)
    return out

s0 = pd.read_parquet(os.path.join(OUT, "sample.parquet"))      # d0 (same method, no mask corr)
s1 = pd.read_parquet(os.path.join(OUT, "sample_d1.parquet"))   # d1 confirmation
r0, r1 = stats(s0, "d0"), stats(s1, "d1")
rows = []
for i, r in cand.iterrows():
    row = dict(idx=int(i), ra=r.ra, dec=r.dec, channel=r.channel, R_arcsec=r.R_arcsec,
               S_frozen=r.S, excess_frozen=r.excess, simbad_nearest=r.SIMBAD_nearest,
               simbad_sep=r.SIMBAD_sep, known120=bool(r.SIMBAD_known120))
    for lab, rr in [("d0", r0), ("d1", r1)]:
        for ch in ("A", "B"):
            nin, nann, B, E, S = rr[ch][i]
            row[f"{lab}_{ch}_Nin"] = nin; row[f"{lab}_{ch}_excess"] = round(E, 1); row[f"{lab}_{ch}_S"] = round(S, 2)
    rows.append(row)
pd.DataFrame(rows).to_csv(os.path.join(OUT, "confirm_d1.csv"), index=False)
print("DONE")
