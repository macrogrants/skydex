import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_oldclusters")
RA0, DEC0 = 80.5, -69.5; COSD = np.cos(np.deg2rad(DEC0))
def tangent(ra, dec): return (ra-RA0)*COSD*3600.0, (dec-DEC0)*3600.0
THR = {"F": (7.0,40.0), "M": (6.0,12.0)}
s0 = pd.read_parquet(os.path.join(OUT, "sample.parquet")); s1 = pd.read_parquet(os.path.join(OUT, "sample_d1.parquet"))
def trees(df):
    return {"F": cKDTree(np.column_stack([df.xi[df.mag>20.5], df.eta[df.mag>20.5]])),
            "M": cKDTree(np.column_stack([df.xi[(df.mag>18.5)&(df.mag<=20.5)], df.eta[(df.mag>18.5)&(df.mag<=20.5)]]))}
def stats_at(tr, xi, eta, R):
    nin = len(tr.query_ball_point([xi,eta], R)); n3 = len(tr.query_ball_point([xi,eta], 3*R)); n15 = len(tr.query_ball_point([xi,eta], 1.5*R))
    nann = n3-n15; ratio = 1.0/6.75  # piR2 / pi((3R)2-(1.5R)2) = 1/6.75
    B = nann*ratio; E = nin-B; S = E/np.sqrt(max(B*(1+ratio),1e-9))
    return nin, nann, B, E, S
t0, t1 = trees(s0), trees(s1)
# --- confirmation at merged candidates ---
cand = pd.read_csv(os.path.join(OUT, "candidates_known.csv")).reset_index(drop=True)
rows = []
for i, r in cand.iterrows():
    row = dict(idx=int(i), ra=r.ra, dec=r.dec, channel=r.channel, R_arcsec=r.R_arcsec, S_frozen=r.S, excess_frozen=r.excess,
               simbad_nearest=r.SIMBAD_nearest, simbad_sep=r.SIMBAD_sep, known120=bool(r.SIMBAD_known120))
    for lab, tt in [("d0",t0),("d1",t1)]:
        for ch in ("F","M"):
            R = float(r.R_arcsec); nin,nann,B,E,S = stats_at(tt[ch], r.xi, r.eta, R)
            row[f"{lab}_{ch}_Nin"]=nin; row[f"{lab}_{ch}_excess"]=round(E,1); row[f"{lab}_{ch}_S"]=round(S,2)
    # frozen confirmation PASS: own channel, own R, d1 S>=3 and excess>0
    ch = r.channel; row["d1_confirm_pass"] = bool(row[f"d1_{ch}_S"]>=3 and row[f"d1_{ch}_excess"]>0)
    rows.append(row)
pd.DataFrame(rows).to_csv(os.path.join(OUT, "confirm_d1.csv"), index=False)
print("confirm rows", len(rows))
# --- positive control: densities at SIMBAD cone positions inside d0 footprint bbox ---
rows2 = []
p = os.path.join(OUT, "simbad_clusters_cone.csv")
if os.path.exists(p):
    sim = pd.read_csv(p); xi_s, eta_s = tangent(sim.ra.values, sim.dec.values)
    inside = (xi_s>=s0.xi.min())&(xi_s<=s0.xi.max())&(eta_s>=s0.eta.min())&(eta_s<=s0.eta.max())
    NAMED = ["NGC 1783","NGC 1916","NGC 1928","NGC 1939","NGC 1978","NGC 2005","NGC 2173","NGC 2210","NGC 2257"]
    for k in np.nonzero(inside)[0]:
        nm = str(sim.main_id.iloc[k]).replace("  "," ").strip()
        for R in (15.0,30.0,60.0):
            row = dict(name=str(sim.main_id.iloc[k]), ra=float(sim.ra.iloc[k]), dec=float(sim.dec.iloc[k]), xi=float(xi_s[k]), eta=float(eta_s[k]), R_arcsec=R, named_old=(nm in NAMED))
            rec=False
            for ch in ("F","M"):
                nin,nann,B,E,S = stats_at(t0[ch], xi_s[k], eta_s[k], R)
                row[f"{ch}_Nin"]=nin; row[f"{ch}_S"]=round(S,2); row[f"{ch}_excess"]=round(E,1)
                sthr,ethr = THR[ch]
                if S>=sthr and E>=ethr: rec=True
            row["above_frozen_any"] = bool(rec); rows2.append(row)
    pc = pd.DataFrame(rows2); pc.to_csv(os.path.join(OUT, "positive_control.csv"), index=False)
    named = pc[pc.named_old]
    print("positive-control SIMBAD clusters in bbox:", pc.name.nunique(), "rows", len(pc))
    print(named.to_string())
    # recovered (any R) among named
    if len(named): print("named recovered any-R:", named.groupby("name").above_frozen_any.max().to_dict())
print("DONE")
