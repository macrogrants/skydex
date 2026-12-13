"""Trail/spike-masked re-ranking of the wave-4 PFAC 1084 parent (RULES.md frozen 2026-12-13).

Reads the wave-4 parent (read-only work/muse_mergers/parent_1084.parquet) and the cached
F158 catalogues (read-only work/highz/cat/1084/), builds the bright point-like AB<19
catalogue exactly as frozen, computes the core+wedge mask for every parent source,
and takes the top 20 of the masked ranking (wave-4 score order, masked removed,
identical greedy 2 arcsec separation). No percentile is recomputed.
usage: 01_mask_rank.py
outputs: work/muse_mergers2/bright_1084.parquet, masked_parent_stats.txt,
         top20_masked_1084.csv, overlap_wave4.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

os.makedirs("work/muse_mergers2", exist_ok=True)
PROG = "1084"
FLUX19 = 10 ** ((31.4 - 19.0) / 2.5)      # nJy at AB 19
FLUX195 = 10 ** ((31.4 - 19.5) / 2.5)     # prefilter buffer (0.5 mag brighter threshold = lower flux)

# ---------- bright catalogue (frozen definition) ----------
COLS = ["ra", "dec", "aper08_flux", "aper08_flux_err", "kron_flux", "is_extended", "visit", "filt"]
files = sorted(glob.glob("work/highz/cat/1084/*.parquet"))
print("cell files", len(files), flush=True)
parts = []
nrows_total = 0
for f in files:
    try:
        d = pd.read_parquet(f, columns=COLS)
    except Exception as e:
        print("skip", f, repr(e)[:80], flush=True); continue
    d = d[d.filt.astype(str).str.lower() == "f158"]
    nrows_total += len(d)
    if len(d) == 0:
        continue
    flux = np.where(d.kron_flux.values > 0, d.kron_flux.values, d.aper08_flux.values)
    sn = d.aper08_flux.values / np.where(d.aper08_flux_err.values != 0, d.aper08_flux_err.values, np.nan)
    keep = (flux > FLUX195) & (sn >= 4)   # buffers: group median AB<19 / SNS>=8 needs rows past these
    if keep.sum() == 0:
        continue
    d = d.loc[keep, ["ra", "dec", "aper08_flux", "aper08_flux_err", "kron_flux", "is_extended", "visit"]].copy()
    d["flux"] = flux[keep]; d["sn08"] = sn[keep]
    d["extf"] = d.is_extended.astype(float).values
    parts.append(d)
print("f158 rows read", nrows_total, "prefiltered rows", sum(len(p) for p in parts), flush=True)
D = pd.concat(parts, ignore_index=True)
D["gx"] = np.round(D.ra.values * 7200).astype(np.int64)
D["gy"] = np.round(D.dec.values * 7200).astype(np.int64)
agg = dict(ra=("ra", "median"), dec=("dec", "median"), nrows=("ra", "size"),
           nvis=("visit", "nunique"), flux=("flux", "median"), sn08=("sn08", "median"),
           extf=("extf", "median"))
# wave-4 flux def: median kron if >0 else median aper08 -- recompute per group properly:
agg["kron_flux"] = ("kron_flux", "median"); agg["aper08_flux"] = ("aper08_flux", "median")
G = D.groupby(["gx", "gy"]).agg(**agg).reset_index()
flux_g = np.where(G.kron_flux.values > 0, G.kron_flux.values, G.aper08_flux.values)
G["m158"] = 31.4 - 2.5 * np.log10(np.where(flux_g > 0, flux_g, np.nan))
bright = G[(G.m158 < 19.0) & (G.sn08 >= 8) & (G.extf <= 0.5) & (G.nrows >= 3) & (G.nvis >= 2)].copy()
print("prefiltered groups", len(G), "bright point-like AB<19:", len(bright), flush=True)
print("bright by tier:", {"m<15": int((bright.m158 < 15).sum()),
      "15-17": int(((bright.m158 >= 15) & (bright.m158 < 17)).sum()),
      "17-19": int(((bright.m158 >= 17) & (bright.m158 < 19)).sum())}, flush=True)
bright.to_parquet("work/muse_mergers2/bright_1084.parquet", index=False)

# ---------- parent (wave-4, read-only) + mask ----------
P = pd.read_parquet("work/muse_mergers/parent_1084.parquet")
print("parent rows", len(P), flush=True)
assert len(P) == 217586

def tier(m):
    # returns R_core, R_spike arcsec
    rc = np.where(m < 15.0, 60.0, np.where(m < 17.0, 40.0, 25.0))
    rs = np.where(m < 15.0, 180.0, np.where(m < 17.0, 120.0, 75.0))
    return rc, rs

bra, bdec, bm = bright.ra.values, bright.dec.values, bright.m158.values
brc, brs = tier(bm)
# 3-D unit vectors; chord for 180 arcsec = 2*sin(0.025deg)
def unit(ra, dec):
    a, d = np.radians(ra), np.radians(dec)
    return np.column_stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
tree = cKDTree(unit(bra, bdec))
pra, pdec = P.ra.values, P.dec.values
pu = unit(pra, pdec)
maxchord = 2 * np.sin(np.radians(180 / 3600) / 2)
neighbours = tree.query_ball_point(pu, r=maxchord)
AXIS = np.array([0, 30, 60, 90, 120, 150], float)
masked = np.zeros(len(P), bool); masked_core = np.zeros(len(P), bool); masked_wedge = np.zeros(len(P), bool)
near_sep = np.full(len(P), np.inf); near_pa = np.full(len(P), np.nan); near_m = np.full(len(P), np.nan)
near_brc = np.full(len(P), np.nan)
for i, idxs in enumerate(neighbours):
    if not idxs:
        continue
    dra = (pra[i] - bra[idxs]) * np.cos(np.radians(pdec[i])) * 3600.0
    ddec = (pdec[i] - bdec[idxs]) * 3600.0
    sep = np.hypot(dra, ddec)
    k = int(np.argmin(sep))
    near_sep[i] = sep[k]; near_m[i] = bm[idxs[k]]; near_brc[i] = brc[idxs[k]]
    near_pa[i] = np.degrees(np.arctan2(dra[k], ddec[k])) % 360.0
    core = sep <= brc[idxs]
    pa_mod = np.degrees(np.arctan2(dra, ddec)) % 180.0
    dang = np.min(np.abs(pa_mod[:, None] - AXIS[None, :] + 0.0), axis=1)  # placeholder amplitude; fixed below
    # angular distance modulo 180 to nearest axis:
    dd = np.abs(((pa_mod[:, None] - AXIS[None, :] + 90) % 180) - 90)
    dang = dd.min(axis=1)
    wedge = (~core) & (sep <= brs[idxs]) & (dang <= 10.0)
    masked_core[i] = bool(core.any()); masked_wedge[i] = bool(wedge.any())
    masked[i] = masked_core[i] or masked_wedge[i]
print("masked: core %d wedge-only %d any %d of %d (%.1f%%)" % (
    masked_core.sum(), (masked_wedge & ~masked_core).sum(), masked.sum(), len(P),
    100 * masked.mean()), flush=True)
P["bright_sep"] = near_sep; P["bright_pa"] = near_pa; P["bright_m"] = near_m
P["bright_Rcore"] = near_brc; P["masked"] = masked; P["masked_core"] = masked_core; P["masked_wedge"] = masked_wedge

# ---------- new top-20: wave-4 score order, masked removed, greedy 2 arcsec ----------
Pu = P[~P.masked].copy()
Pu = Pu.sort_values(["score", "ra", "dec"], ascending=[False, True, True]).reset_index(drop=True)
def sep_arcsec(ra1, dec1, ra2, dec2):
    return 3600 * np.hypot((ra1 - ra2) * np.cos(np.radians(dec1)), dec1 - dec2)
sel = []; sra = []; sdec = []
for i in range(len(Pu)):
    r = Pu.iloc[i]
    if all(sep_arcsec(r.ra, r.dec, a, b) > 2.0 for a, b in zip(sra, sdec)):
        sel.append(i); sra.append(r.ra); sdec.append(r.dec)
    if len(sel) >= 20:
        break
top = Pu.iloc[sel].copy(); top["new_rank"] = np.arange(1, 21)
print("new top20 wave4 ranks:", top["rank"].astype(int).tolist(), flush=True)
top.to_csv("work/muse_mergers2/top20_masked_1084.csv", index=False)

# ---------- overlap with wave-4 inspected 1084 set + MM-1084-19 dedupe ----------
W = pd.read_csv("work/muse_mergers/targets.csv")
W = W[W.code.str.startswith("MM-1084")].copy()
rows = []
for r in top.itertuples():
    d = sep_arcsec(r.ra, r.dec, W.ra.values, W.dec.values)
    j = int(np.argmin(d))
    rows.append(dict(new_rank=int(r.new_rank), ra=r.ra, dec=r.dec, wave4_rank=int(r.rank),
                     nearest_wave4_code=W.code.iloc[j], nearest_wave4_kind=W.kind.iloc[j],
                     sep_arcsec=float(d[j]), mm1084_19_separation_arcsec=float(
                         sep_arcsec(r.ra, r.dec, 263.6241678313528, 73.13208968421073))))
ov = pd.DataFrame(rows); ov.to_csv("work/muse_mergers2/overlap_wave4.csv", index=False)
print(ov.to_string(index=False), flush=True)

# wave-4 top20 / controls: how many masked?
def masked_at(ra, dec):
    d = sep_arcsec(ra, dec, pra, pdec)
    return bool(masked[int(np.argmin(d))]) if len(d) else False
wtop = pd.read_csv("work/muse_mergers/top20_1084.csv")
ctl = pd.read_csv("work/muse_mergers/controls_1084.csv")
def near_parent_mask(df):
    out = []
    for r in df.itertuples():
        d = sep_arcsec(r.ra, r.dec, pra, pdec); j = int(np.argmin(d))
        out.append(bool(masked[j]) if d[j] < 2.0 else None)
    return out
stats = dict(prog=PROG, f158_rows=nrows_total, prefiltered_rows=int(sum(len(p) for p in parts)),
             prefiltered_groups=int(len(G)), bright=int(len(bright)),
             bright_m_lt15=int((bright.m158 < 15).sum()),
             bright_15_17=int(((bright.m158 >= 15) & (bright.m158 < 17)).sum()),
             bright_17_19=int(((bright.m158 >= 17) & (bright.m158 < 19)).sum()),
             parent=int(len(P)), masked_core=int(masked_core.sum()),
             masked_wedge_only=int((masked_wedge & ~masked_core).sum()),
             masked_any=int(masked.sum()), unmasked=int((~masked).sum()),
             wave4_top20_masked=near_parent_mask(wtop),
             wave4_controls_masked=near_parent_mask(ctl),
             new_top20_wave4_ranks=top["rank"].astype(int).tolist(),
             overlap_within2=int((ov.sep_arcsec <= 2.0).sum()),
             mm1084_19_in_new_top20=bool((ov.mm1084_19_separation_arcsec <= 2.0).any()))
json.dump(stats, open("work/muse_mergers2/mask_stats.json", "w"), indent=1, default=str)
with open("work/muse_mergers2/masked_parent_stats.txt", "w") as fh:
    fh.write(json.dumps(stats, indent=1, default=str) + "\n")
    fh.write("\nnew top20:\n" + top[["new_rank", "rank", "ra", "dec", "m158", "score", "ellipticity",
           "semimajor", "segment_area", "nn_distance", "growth", "bright_sep", "bright_m"]].to_string(index=False) + "\n")
    fh.write("\noverlap:\n" + ov.to_string(index=False) + "\n")
print(json.dumps(stats, default=str), flush=True)
print(top[["new_rank", "rank", "ra", "dec", "m158", "score", "bright_sep", "bright_m"]].to_string(index=False), flush=True)
