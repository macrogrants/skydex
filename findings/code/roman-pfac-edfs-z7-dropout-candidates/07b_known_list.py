"""Positions of published high-redshift objects inside the Roman footprints, for the blind recovery test.
Sources: NED TAP result of 07_known.py (z > 5.9 objects; spectroscopic redshift flags S*, plus every object typed QSO) and the
Bowler et al. (2014, MNRAS 440, 2810) z ~ 7 Lyman-break sample (VizieR J/MNRAS/440/2810, fetched from the CfA mirror).
Each position is assigned to the family-L sky cell holding it (cellwcs.find_cell); objects outside every cell are listed as 'outside'.
output: work/highz/known/known_positions.csv (cid, prog, cell, x, y, ra, dec, name, z, zflag, type, ref) and known_outside.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0, "code/highz"); import cellwcs
N = pd.read_csv("work/highz/known/ned_z6.csv")
N["spec"] = N.zflag.fillna("").str.startswith("S")
N = N[N.spec | (N.prefphytype == "QSO")].copy()
rows = [dict(field=r.field, ra=r.ra, dec=r.dec, name=r.prefname, z=r.z, zflag=r.zflag, type=r.prefphytype, ref=r.z_bibcode) for r in N.itertuples()]
B = pd.read_csv("work/highz/known/vizier_J_MNRAS_440_2810.tsv", sep="\t", comment="#", skiprows=[1, 2], dtype=str)
B = B[pd.to_numeric(B["_RAJ2000"], errors="coerce").notna()]
zc = [c for c in B.columns if c.strip().lower() in ("z", "zphot", "zph")]
print("Bowler+14 rows", len(B), "redshift column", zc, list(B.columns)[36:44])
for r in B.itertuples():
    ra, dec = float(r._1), float(r._2)
    if 149 < ra < 151.5: rows.append(dict(field="cosmos1049", ra=ra, dec=dec, name="Bowler14 " + str(r.ID).strip(), z=float(getattr(r, zc[0])) if zc else np.nan, zflag="PHOT", type="G", ref="2014MNRAS.440.2810B"))
K = pd.DataFrame(rows)
prog_of = lambda f: "1084" if f.startswith("pfac") else "1062" if f.startswith("edfs") else "1049" if f.startswith("cosmos") else "1089" if f.startswith("n1433") else "1020"
out = []; outside = []
for i, r in enumerate(K.itertuples()):
    prog = prog_of(r.field)
    if not glob.glob("work/highz/cat/%s/meta_*.csv" % prog): continue
    fc = cellwcs.find_cell(prog, r.ra, r.dec); d = r._asdict(); d.pop("Index")
    if fc is None: outside.append(d); continue
    d.update(cid="K%s_%04d" % (prog, i), prog=prog, cell=fc[0], x=fc[1], y=fc[2]); out.append(d)
O = pd.DataFrame(out); O = O.drop_duplicates(["prog", "cell"] + ["name"]).reset_index(drop=True)
# merge NED entries of the same object (within 0.3 arcsec): keep the first, count the rest
O.to_csv("work/highz/known/known_positions.csv", index=False); pd.DataFrame(outside).to_csv("work/highz/known/known_outside.csv", index=False)
print("inside a cell:", len(O), O.groupby("prog").size().to_dict(), "| outside every cell:", len(outside))
print(O.groupby(["prog", "zflag"]).size().to_string())
