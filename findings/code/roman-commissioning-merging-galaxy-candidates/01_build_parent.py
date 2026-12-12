"""Parent sample + frozen catalogue morphology ranking for one program (RULES.md, frozen 2026-12-12).
Reads cached L3-cell L4 catalogues in work/highz/cat/<prog>/ (read-only), f158 rows only.
Consolidates repeat detections on a 0.5 arcsec grid, applies the frozen parent cuts,
computes the equal-weight percentile-rank score, takes the greedy 2-arcsec-separated top 20,
and draws the 10-per-field bulk controls (seed 20261212).
usage: 01_build_parent.py <prog>
outputs: work/muse_mergers/parent_<prog>.parquet, top20_<prog>.csv, controls_<prog>.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd

prog = sys.argv[1]
os.makedirs("work/muse_mergers", exist_ok=True)

# family L/R per cell from cached meta, same test as code/highz/cellwcs.py
meta = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in sorted(glob.glob("work/highz/cat/%s/meta_*.csv" % prog))], ignore_index=True)
meta = meta.drop_duplicates("cell").set_index("cell")[["ra_ref", "dec_ref", "x_ref", "y_ref", "ra_c", "dec_c"]].astype(float)
PS = 0.055 / 3600.0
a0, d0 = np.radians(meta.ra_ref), np.radians(meta.dec_ref); a, d = np.radians(meta.ra_c), np.radians(meta.dec_c)
cosc = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
xi = np.degrees(np.cos(d) * np.sin(a - a0) / cosc) / PS
fam = {}
for cell in meta.index:
    fam[cell] = "L" if abs(meta.loc[cell, "x_ref"] - xi[cell] - 2499.5) < 3 else ("R" if abs(meta.loc[cell, "x_ref"] + xi[cell] - 2499.5) < 3 else "?")
print(prog, "cells by family:", pd.Series(fam).value_counts().to_dict(), flush=True)

COLS = ["ra", "dec", "x_centroid", "y_centroid", "segment_area", "semimajor", "semiminor",
        "ellipticity", "kron_radius", "nn_distance", "fluxfrac_radius_50", "det_significance",
        "aper02_flux", "aper08_flux", "aper08_flux_err", "kron_flux", "is_extended",
        "psf_flags", "visit", "filt"]
files = sorted(glob.glob("work/highz/cat/%s/*.parquet" % prog))
print(prog, len(files), "cell files", flush=True)
parts, lparts = [], []
for f in files:
    cell = os.path.basename(f)[:-8]
    try:
        d = pd.read_parquet(f, columns=COLS)
    except Exception as e:
        print("skip", f, e, flush=True); continue
    d = d[d.filt.astype(str).str.lower() == "f158"].copy()
    if len(d) == 0:
        continue
    d["cellfile"] = cell
    d["visit"] = d.visit.astype(str)
    d["gx"] = np.round(d.ra.values * 7200).astype(np.int64)
    d["gy"] = np.round(d.dec.values * 7200).astype(np.int64)
    if fam.get(cell) == "L":
        lparts.append(d)
    parts.append(d)
L = pd.concat(lparts, ignore_index=True) if lparts else pd.DataFrame()
D = pd.concat(parts, ignore_index=True)
print(prog, "f158 rows", len(D), "family-L rows", len(L), flush=True)

with np.errstate(divide="ignore", invalid="ignore"):
    D["sn08"] = D.aper08_flux.values / D.aper08_flux_err.values
    D["growth"] = np.where(D.aper02_flux.values > 0, D.aper08_flux.values / np.where(D.aper02_flux.values > 0, D.aper02_flux.values, np.nan), np.nan)
D["extf"] = D.is_extended.astype(float).values

agg = dict(ra=("ra", "median"), dec=("dec", "median"), nrows=("ra", "size"), nvis=("visit", "nunique"),
           kron_flux=("kron_flux", "median"), aper08_flux=("aper08_flux", "median"),
           aper02_flux=("aper02_flux", "median"), sn08=("sn08", "median"),
           semimajor=("semimajor", "median"), semiminor=("semiminor", "median"),
           ellipticity=("ellipticity", "median"), segment_area=("segment_area", "median"),
           nn_distance=("nn_distance", "median"), r50=("fluxfrac_radius_50", "median"),
           growth=("growth", "median"), extf=("extf", "median"), psf_flags=("psf_flags", "median"))
G = D.groupby(["gx", "gy"]).agg(**agg).reset_index()
print(prog, "consolidated sources", len(G), flush=True)

# representative family-L detection per group
if len(L):
    rep = L.drop_duplicates(["gx", "gy"], keep="first")[["gx", "gy", "cellfile", "x_centroid", "y_centroid", "visit"]]
    rep = rep.rename(columns={"cellfile": "rep_cell", "x_centroid": "rep_x", "y_centroid": "rep_y", "visit": "rep_visit"})
    # n family-L rows per group (detections, incl. overlapping cells)
    nl = L.groupby(["gx", "gy"]).size().rename("nLrows").reset_index()
    G = G.merge(rep, on=["gx", "gy"], how="left").merge(nl, on=["gx", "gy"], how="left")
else:
    G["rep_cell"] = np.nan; G["rep_x"] = np.nan; G["rep_y"] = np.nan; G["rep_visit"] = np.nan; G["nLrows"] = 0

flux = np.where(G.kron_flux.values > 0, G.kron_flux.values, G.aper08_flux.values)
G["m158"] = 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))
G["flux158"] = flux

# Amendment A1 (2026-12-12, RULES.md): repeat-detection requirement, added
# before any pixel inspection after single-row groups dominated the first build.
parent = G[(G.m158 >= 18.0) & (G.m158 <= 24.0) & (G.sn08 >= 8) & (G.extf > 0.5) &
           (G.semimajor >= 0.12) & (G.r50 >= 0.12) & (G.psf_flags == 0) &
           (G.nrows >= 3) & (G.nvis >= 2)].copy()
print(prog, "parent", len(parent), flush=True)

def pct(x):
    return pd.Series(x).rank(pct=True, method="average").values

parent["p_ell"] = pct(parent.ellipticity.values)
parent["p_semi"] = pct(np.log10(np.clip(parent.semimajor.values, 1e-3, None)))
parent["p_seg"] = pct(np.log10(np.clip(parent.segment_area.values, 1e-3, None)))
parent["p_growth"] = pct(np.log10(np.clip(parent.growth.values, 10 ** -0.5, 10 ** 1.5)))
parent["p_nn"] = pct(-np.log10(np.clip(parent.nn_distance.values, 1e-3, None)))
parent["score"] = parent.p_ell + parent.p_semi + parent.p_seg + parent.p_growth + parent.p_nn
parent = parent.sort_values(["score", "ra", "dec"], ascending=[False, True, True]).reset_index(drop=True)
parent["rank"] = np.arange(1, len(parent) + 1)

def sep_arcsec(ra1, dec1, ra2, dec2):
    return 3600 * np.hypot((ra1 - ra2) * np.cos(np.radians(dec1)), dec1 - dec2)

idx = []
sel_ra, sel_dec = [], []
for i in range(len(parent)):
    r = parent.iloc[i]
    if all(sep_arcsec(r.ra, r.dec, a, b) > 2.0 for a, b in zip(sel_ra, sel_dec)):
        idx.append(i); sel_ra.append(r.ra); sel_dec.append(r.dec)
    if len(idx) >= 20:
        break
top = parent.iloc[idx].copy()
print(prog, "top20 (rank column is position in ranked parent):", top["rank"].tolist(), flush=True)

rng = np.random.default_rng(20261212)
cand = parent.drop(index=top.index).copy()
mask = np.ones(len(cand), bool)
ra_c, dec_c = cand.ra.values, cand.dec.values
for a, b in zip(sel_ra, sel_dec):
    mask &= sep_arcsec(ra_c, dec_c, a, b) > 2.0
cand = cand[mask]
draw = rng.choice(len(cand), size=10, replace=False)
controls = cand.iloc[sorted(draw)].copy()

parent.to_parquet("work/muse_mergers/parent_%s.parquet" % prog, index=False)
top.to_csv("work/muse_mergers/top20_%s.csv" % prog, index=False)
controls.to_csv("work/muse_mergers/controls_%s.csv" % prog, index=False)
summ = dict(prog=prog, cells=len(files), families=pd.Series(fam).value_counts().to_dict(),
            f158_rows=int(len(D)), consolidated=int(len(G)), parent=int(len(parent)),
            top_ranks=top["rank"].astype(int).tolist())
print(json.dumps(summ), flush=True)
print(top[["ra", "dec", "m158", "score", "ellipticity", "semimajor", "segment_area", "nn_distance", "growth", "rep_cell"]].to_string(index=False), flush=True)
