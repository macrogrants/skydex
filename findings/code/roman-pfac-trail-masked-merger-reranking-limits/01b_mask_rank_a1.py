"""Amendment A1 masked ranking (RULES.md A1, 2026-12-13). Bright catalogue from
01_mask_rank.py (work/muse_mergers2/bright_1084.parquet, unchanged definition).
A1 geometry: cores 20/12/8 arcsec by tier (m<15 / 15-17 / 17-19); corridors
transverse <=2.0 arcsec to axes {0,30,60,90,120,150} mod 180, sep <=180 (m<15)
or <=120 (15-17) arcsec; no corridor beyond core for 17-19. Wave-4 score order
reused unchanged; masked removed; identical greedy 2 arcsec selection.
usage: 01b_mask_rank_a1.py
outputs: top20_masked_1084.csv (A1 primary), overlap_wave4.csv, mask_stats.json,
         masked_parent_stats.txt (overwrite v1-named files; v1 copies kept suffixed)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

B = pd.read_parquet("work/muse_mergers2/bright_1084.parquet")
P = pd.read_parquet("work/muse_mergers/parent_1084.parquet")
print("bright", len(B), "parent", len(P), flush=True)
bra, bdec, bm = B.ra.values, B.dec.values, B.m158.values
brc = np.where(bm < 15, 20.0, np.where(bm < 17, 12.0, 8.0))
brs = np.where(bm < 15, 180.0, np.where(bm < 17, 120.0, 8.0))  # 17-19: corridor = core only
AXIS = np.array([0, 30, 60, 90, 120, 150], float)

def unit(ra, dec):
    a, d = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    return np.column_stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
tree = cKDTree(unit(bra, bdec))
pra, pdec = P.ra.values, P.dec.values
neigh = tree.query_ball_point(unit(pra, pdec), r=2 * np.sin(np.radians(180 / 3600) / 2))
masked = np.zeros(len(P), bool); mcore = np.zeros(len(P), bool); mcorr = np.zeros(len(P), bool)
near_sep = np.full(len(P), np.inf); near_m = np.full(len(P), np.nan)
for i, idxs in enumerate(neigh):
    if not idxs:
        continue
    dra = (pra[i] - bra[idxs]) * np.cos(np.radians(pdec[i])) * 3600.0
    ddec = (pdec[i] - bdec[idxs]) * 3600.0
    sep = np.hypot(dra, ddec)
    j = int(np.argmin(sep)); near_sep[i] = sep[j]; near_m[i] = bm[idxs[j]]
    core = sep <= brc[idxs]
    pa = np.degrees(np.arctan2(dra, ddec)) % 180.0
    dang = np.min(np.abs(((pa[:, None] - AXIS[None, :] + 90) % 180) - 90), axis=1)
    trans = sep * np.sin(np.radians(dang))
    corr = (sep <= brs[idxs]) & (trans <= 2.0)
    mcore[i] = bool(core.any()); mcorr[i] = bool(corr.any()); masked[i] = mcore[i] or mcorr[i]
print("A1 masked core %d corr %d any %d/%d (%.2f%%) unmasked %d" % (
    mcore.sum(), mcorr.sum(), masked.sum(), len(P), 100 * masked.mean(), (~masked).sum()), flush=True)
P["bright_sep"] = near_sep; P["bright_m"] = near_m; P["masked_a1"] = masked
P["masked_core_a1"] = mcore; P["masked_corr_a1"] = mcorr
P.to_parquet("work/muse_mergers2/parent_masked_a1.parquet", index=False)

def sep_arcsec(ra1, dec1, ra2, dec2):
    return 3600 * np.hypot((ra1 - ra2) * np.cos(np.radians(dec1)), dec1 - dec2)
Pu = P[~P.masked_a1].sort_values(["score", "ra", "dec"], ascending=[False, True, True]).reset_index(drop=True)
sel = []; sra = []; sdec = []
for i in range(len(Pu)):
    r = Pu.iloc[i]
    if all(sep_arcsec(r.ra, r.dec, a, b) > 2.0 for a, b in zip(sra, sdec)):
        sel.append(i); sra.append(r.ra); sdec.append(r.dec)
    if len(sel) >= 20:
        break
top = Pu.iloc[sel].copy(); top["new_rank"] = np.arange(1, 21)
print("A1 top20 wave4 ranks:", top["rank"].astype(int).tolist(), flush=True)
top.to_csv("work/muse_mergers2/top20_masked_1084.csv", index=False)

W = pd.read_csv("work/muse_mergers/targets.csv"); W = W[W.code.str.startswith("MM-1084")].copy()
rows = []
for r in top.itertuples():
    d = sep_arcsec(r.ra, r.dec, W.ra.values, W.dec.values); j = int(np.argmin(d))
    rows.append(dict(new_rank=int(r.new_rank), ra=r.ra, dec=r.dec, wave4_rank=int(r.rank),
                     nearest_wave4_code=W.code.iloc[j], nearest_wave4_kind=W.kind.iloc[j],
                     sep_arcsec=float(d[j]),
                     mm1084_19_separation_arcsec=float(sep_arcsec(r.ra, r.dec, 263.6241678313528, 73.13208968421073))))
ov = pd.DataFrame(rows); ov.to_csv("work/muse_mergers2/overlap_wave4.csv", index=False)
print(ov.to_string(index=False), flush=True)

def near_mask(df):
    out = []
    for r in df.itertuples():
        d = sep_arcsec(r.ra, r.dec, pra, pdec); j = int(np.argmin(d))
        out.append(bool(masked[j]) if d[j] < 2.0 else None)
    return out
wtop = pd.read_csv("work/muse_mergers/top20_1084.csv"); ctl = pd.read_csv("work/muse_mergers/controls_1084.csv")
stats = dict(amendment="A1", bright=int(len(B)),
             bright_m_lt15=int((bm < 15).sum()), bright_15_17=int(((bm >= 15) & (bm < 17)).sum()),
             bright_17_19=int(((bm >= 17) & (bm < 19)).sum()),
             parent=int(len(P)), masked_core_a1=int(mcore.sum()), masked_corr_a1=int(mcorr.sum()),
             masked_any_a1=int(masked.sum()), unmasked_a1=int((~masked).sum()),
             wave4_top20_masked_a1=near_mask(wtop), wave4_controls_masked_a1=near_mask(ctl),
             mm1084_19_masked_a1=bool(near_mask(pd.DataFrame([dict(ra=263.6241678313528, dec=73.13208968421073)]))[0]),
             new_top20_wave4_ranks=top["rank"].astype(int).tolist(),
             overlap_within2=int((ov.sep_arcsec <= 2.0).sum()),
             mm1084_19_in_new_top20=bool((ov.mm1084_19_separation_arcsec <= 2.0).any()))
json.dump(stats, open("work/muse_mergers2/mask_stats.json", "w"), indent=1, default=str)
with open("work/muse_mergers2/masked_parent_stats.txt", "w") as fh:
    fh.write("A1 (primary). v1 superseded stats in mask_stats_v1superseded.json\n")
    fh.write(json.dumps(stats, indent=1, default=str) + "\n\nnew top20 (A1):\n" +
             top[["new_rank", "rank", "ra", "dec", "m158", "score", "ellipticity", "semimajor",
                  "segment_area", "nn_distance", "growth", "bright_sep", "bright_m"]].to_string(index=False) +
             "\n\noverlap:\n" + ov.to_string(index=False) + "\n")
print(top[["new_rank", "rank", "ra", "dec", "m158", "score", "bright_sep", "bright_m"]].to_string(index=False), flush=True)
print("done", flush=True)
