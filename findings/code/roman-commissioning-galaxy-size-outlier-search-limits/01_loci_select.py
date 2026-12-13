import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Size-magnitude loci + both-tail outlier selection per frozen RULES (2026-12-12 17:25 UTC).
# usage: 01_loci_select.py <prog>   (one worker per field, max 2; load gate in run_all.sh)
import sys, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree

prog = sys.argv[1]
FILES = {"1062": ["work/highz/master/1062_0.parquet", "work/highz/master/1062_1.parquet"],
         "1084": [f"work/highz/master/1084_{i}.parquet" for i in range(4)],
         "1049": ["work/muse_compactgal/master/1049_0.parquet"]}
M = pd.concat([pd.read_parquet(p) for p in FILES[prog]], ignore_index=True)
n_raw = len(M)
M["f2"] = M.f2_f158.to_numpy(float); M["e2"] = M.e2_f158.to_numpy(float)
M["r50"] = M.r50_f158.to_numpy(float); M["ext"] = M.ext_f158.to_numpy(float)
M["q"] = np.where(M.f2 > 0, M.f4_f158.to_numpy(float) / np.where(M.f2 == 0, np.nan, M.f2), np.nan)
M["m158"] = 31.4 - 2.5 * np.log10(np.where(M.f2 > 0, M.f2, np.nan))
M["sn"] = M.f2 / np.where(M.e2 > 0, M.e2, np.nan)
# dedupe 1.5 arcsec across cells, brightest F158 first (projected coords)
dec0 = np.deg2rad(np.nanmedian(M.dec.to_numpy(float)))
sx = M.ra.to_numpy(float) * np.cos(dec0) * 3600.0; sy = M.dec.to_numpy(float) * 3600.0
order = np.argsort(-np.where(np.isfinite(M.f2.to_numpy(float)), M.f2.to_numpy(float), -np.inf))
cellsz = 1.5; grid = {}; keep = np.zeros(len(M), bool)
for idx in order:
    if not np.isfinite(sx[idx] + sy[idx]):
        continue
    gx, gy = int(np.floor(sx[idx] / cellsz)), int(np.floor(sy[idx] / cellsz)); dup = False
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for j in grid.get((gx + dx, gy + dy), ()):
                if (sx[idx] - sx[j]) ** 2 + (sy[idx] - sy[j]) ** 2 < cellsz ** 2:
                    dup = True; break
            if dup: break
        if dup: break
    if not dup:
        keep[idx] = True; grid.setdefault((gx, gy), []).append(idx)
M = M[keep].reset_index(drop=True); n_dedup = len(M)
span = M.t1_f158.to_numpy(float) - M.t0_f158.to_numpy(float)
Q = (np.isfinite(M.f2.to_numpy(float)) & (M.f2.to_numpy(float) > 0) & np.isfinite(M.r50.to_numpy(float)) & (M.r50.to_numpy(float) > 0)
     & (M.sn.to_numpy(float) >= 8) & (M.m158.to_numpy(float) >= 19.0) & (M.m158.to_numpy(float) <= 24.5)
     & ((M.nsn5_f158.to_numpy(float) >= 2) | ((M.ndet_f158.to_numpy(float) >= 2) & (span > 1.0)))
     & (M.x.to_numpy(float) >= 200) & (M.x.to_numpy(float) <= 4800) & (M.y.to_numpy(float) >= 200) & (M.y.to_numpy(float) <= 4800))
Qm = M[Q].copy(); nQ = len(Qm)
edges = np.arange(19.0, 25.0, 0.5); nb = len(edges) - 1
def binidx(mag): return np.clip(np.digitize(mag, edges) - 1, 0, nb - 1)
def mad_sig(v):
    v = v[np.isfinite(v)]
    if len(v) == 0: return np.nan, np.nan, 0
    med = float(np.median(v)); sg = float(1.4826 * np.median(np.abs(v - med)))
    return med, sg, len(v)
# galaxy locus: merge bins with n<100 into adjacent lower bin (lowest into upper)
gal = Qm[Qm.ext.to_numpy(float) >= 0.50]
gi = gal.index.to_numpy(); gbin = binidx(gal.m158.to_numpy(float))
groups = [[b] for b in range(nb)]
changed = True
while changed and len(groups) > 1:
    changed = False
    for gi_ in range(len(groups)):
        n = int(np.sum(np.isin(gbin, groups[gi_])))
        if n < 100:
            if gi_ > 0: groups[gi_ - 1] = groups[gi_ - 1] + groups[gi_]
            else: groups[gi_ + 1] = groups[gi_] + groups[gi_ + 1]
            del groups[gi_]; changed = True; break
bin2group = np.zeros(nb, int)
locus = []
for gi_, grp in enumerate(groups):
    sel = np.isin(gbin, grp); logr = np.log10(gal.r50.to_numpy(float)[sel])
    med_lr, sg_lr, n = mad_sig(logr); med_r, _, _ = mad_sig(gal.r50.to_numpy(float)[sel])
    for b in grp: bin2group[b] = gi_
    locus.append(dict(group=gi_, bins=",".join(str(b) for b in grp), mag_lo=float(edges[min(grp)]), mag_hi=float(edges[max(grp) + 1]),
                      n_gal=n, med_r50=med_r, med_logr=med_lr, sig_logr=sg_lr))
LOC = pd.DataFrame(locus); LOC.to_csv(f"work/muse_sizeoutliers/results/loci_{prog}.csv", index=False)
# star locus per original bin; bins n<50 inherit nearest lower populated bin
star = Qm[Qm.ext.to_numpy(float) < 0.10]; sbin = binidx(star.m158.to_numpy(float))
star_med = np.full(nb, np.nan); star_sig = np.full(nb, np.nan); star_n = np.zeros(nb, int)
for b in range(nb):
    v = star.r50.to_numpy(float)[sbin == b]; star_n[b] = int(np.sum(np.isfinite(v)))
    if star_n[b] >= 50: star_med[b], star_sig[b], _ = mad_sig(v)
for b in range(nb):
    if not np.isfinite(star_med[b]):
        for bb in range(b - 1, -1, -1):
            if np.isfinite(star_med[bb]): star_med[b], star_sig[b] = star_med[bb], star_sig[bb]; break
gmed_lr = LOC.med_logr.to_numpy(float)[bin2group]; gsig_lr = LOC.sig_logr.to_numpy(float)[bin2group]
def tail_mask(r50, mag, extv, sn_):
    b = binidx(mag); g = bin2group[b]; logres = np.log10(r50) - gmed_lr[g]; z = logres / np.where(gsig_lr[g] > 0, gsig_lr[g], np.nan)
    large = (logres >= 0.30) & (z >= 5) & (r50 >= 1.00) & (extv >= 0.50)
    compact = (logres <= -0.30) & (z <= -1.5) & (r50 <= 0.30) & (extv >= 0.50) & (r50 > star_med[b] + 3 * star_sig[b])  # A1 v2 compact (RULES amendment 2026-12-12 17:28 UTC)
    return large, compact, logres, z, b
r50v = Qm.r50.to_numpy(float); magv = Qm.m158.to_numpy(float); extv = Qm.ext.to_numpy(float)
large, compact, logres, zlog, bb = tail_mask(r50v, magv, extv, Qm.sn.to_numpy(float))
P = Qm[large | compact].copy()
P["tail"] = np.where(large[large | compact], "large", "compact")
P["logres"] = logres[large | compact]; P["z_log"] = zlog[large | compact]; P["mag_bin"] = bb[large | compact]
P["locus_med_r50"] = LOC.med_r50.to_numpy(float)[bin2group[bb[large | compact]]]
P["star_med_r50_bin"] = star_med[bb[large | compact]]; P["star_sig_r50_bin"] = star_sig[bb[large | compact]]
P["q_f158"] = P.f4_f158.to_numpy(float) / P.f2.to_numpy(float)
P["date_span_d"] = P.t1_f158.to_numpy(float) - P.t0_f158.to_numpy(float)
# artefact exclusions per cell
P["nn1_arcsec"] = np.nan; P["nn1_f2ratio"] = np.nan; P["bright_dist_arcsec"] = np.nan; P["artefact_reason"] = ""
full = M  # deduped master for neighbour trees
bycell = {c: g for c, g in full.groupby("cell")}
for ix, r in P.iterrows():
    g = bycell.get(r.cell)
    if g is None: continue
    xy = np.c_[g.x.to_numpy(float), g.y.to_numpy(float)] * 0.055
    d = np.hypot(xy[:, 0] - float(r.x) * 0.055, xy[:, 1] - float(r.y) * 0.055)
    same = np.isclose(g.ra.to_numpy(float), float(r.ra)) & np.isclose(g.dec.to_numpy(float), float(r.dec))
    d[same] = np.inf
    j = int(np.argmin(d)); P.at[ix, "nn1_arcsec"] = float(d[j])
    P.at[ix, "nn1_f2ratio"] = float(g.f2.to_numpy(float)[j] / float(r.f2)) if float(r.f2) > 0 else np.nan
    bm = g.m158.to_numpy(float) < 17.5
    P.at[ix, "bright_dist_arcsec"] = float(np.min(d[bm])) if np.any(bm) else np.nan
    reasons = []
    if P.at[ix, "nn1_arcsec"] < 1.0 and P.at[ix, "nn1_f2ratio"] >= 0.1: reasons.append("blend-risk")
    if np.isfinite(P.at[ix, "bright_dist_arcsec"]) and P.at[ix, "bright_dist_arcsec"] < 5.0: reasons.append("bright-star-proximity")
    P.at[ix, "artefact_reason"] = ";".join(reasons)
P["excluded"] = P.artefact_reason != ""
# ranked subset: top40 per tail among non-excluded by |z|
P["rank_in_tail"] = -1; P["in_ranked"] = False
for t in ("large", "compact"):
    sel = P[(P["tail"] == t) & (~P.excluded)].assign(az=lambda d: d.z_log.abs()).sort_values(["az", "logres"], ascending=[False, False])
    idxs = sel.index.to_numpy()[:40]
    P.loc[idxs, "rank_in_tail"] = np.arange(1, len(idxs) + 1); P.loc[idxs, "in_ranked"] = True
cols = ["prog", "cell", "x", "y", "ra", "dec", "tail", "m158", "sn", "r50", "q", "ext", "fwhm_f158", "logres", "z_log", "mag_bin",
        "locus_med_r50", "star_med_r50_bin", "star_sig_r50_bin", "nn1_arcsec", "nn1_f2ratio", "bright_dist_arcsec", "artefact_reason",
        "excluded", "in_ranked", "rank_in_tail", "nsn5_f158", "ndet_f158", "ncov_f158", "t0_f158", "t1_f158", "date_span_d", "flag_f158",
        "f2_f158", "f2_f062", "f2_f087", "f2_f106", "f2_f129", "f2_f184", "r50_f062", "r50_f106", "r50_f184"]
for c in cols:
    if c not in P.columns: P[c] = np.nan
P[cols].to_csv(f"work/muse_sizeoutliers/results/passers_{prog}.csv", index=False)
# controls on Q ext>=0.5 sample
rng = np.random.default_rng(20261212)
gsel = extv >= 0.50
gr, gm, ge = r50v[gsel], magv[gsel], extv[gsel]
def counts(rr, mm):
    la, co, _, _, _ = tail_mask(rr, mm, ge, None); return int(la.sum()), int(co.sum())
real = counts(gr, gm)
k1 = []; k2 = []
for it in range(3):
    k1.append(counts(gr, rng.permutation(gm)))
    r2 = gr.copy(); b1 = np.clip(((gm - 19.0) // 1).astype(int), 0, 5)
    for b in range(6):
        sel = b1 == b; r2[sel] = rng.permutation(gr[sel])
    k2.append(counts(r2, gm))
# K3 star reservoir: ext<0.1 passing compact residual cuts without ext requirement
K3 = 0
if len(star):
    la3, co3, _, _, _ = tail_mask(star.r50.to_numpy(float), star.m158.to_numpy(float), np.full(len(star), 0.9), None)
    K3 = int(co3.sum())
summ = dict(prog=prog, n_raw=int(n_raw), n_dedup=int(n_dedup), nQ=int(nQ), n_gal_locus=int(len(gal)), n_star=int(len(star)),
            real_large=real[0], real_compact=real[1],
            K1_magshuffle=[[int(a), int(b)] for a, b in k1], K2_sizeshuffle=[[int(a), int(b)] for a, b in k2], K3_star_reservoir_compact=K3,
            passers_large=int((P["tail"] == "large").sum()), passers_compact=int((P["tail"] == "compact").sum()),
            excluded_large=int(((P["tail"] == "large") & P.excluded).sum()), excluded_compact=int(((P["tail"] == "compact") & P.excluded).sum()),
            ranked_large=int(((P["tail"] == "large") & P.in_ranked).sum()), ranked_compact=int(((P["tail"] == "compact") & P.in_ranked).sum()),
            locus=LOC.to_dict("records"),
            star_locus=[dict(bin=int(b), mag_lo=float(edges[b]), n=int(star_n[b]), med_r50=float(star_med[b]), sig_r50=float(star_sig[b])) for b in range(nb)])
json.dump(summ, open(f"work/muse_sizeoutliers/results/selection_{prog}.json", "w"), indent=1, default=float)
# locus plot
fig, ax = plt.subplots(figsize=(8, 5))
s1 = gal[(gal.m158 <= 22)]
ax.plot(s1.m158, s1.r50, ".", ms=1, alpha=0.25, label="galaxy sample (m<=22 subsample)")
sf = star[star.m158 <= 22]; ax.plot(sf.m158, sf.r50, ".", ms=1, alpha=0.25, label="star sample (m<=22 subsample)")
for _, rr in LOC.iterrows():
    ax.plot([rr.mag_lo, rr.mag_hi], [rr.med_r50, rr.med_r50], "k-", lw=2)
ax.plot(P[P["tail"]=="large"].m158, P[P["tail"]=="large"].r50, "ro", ms=5, label="large passers")
ax.plot(P[P["tail"]=="compact"].m158, P[P["tail"]=="compact"].r50, "bs", ms=5, label="compact passers")
ax.set_yscale("log"); ax.set_xlabel("m158_ap"); ax.set_ylabel("r50_f158 (arcsec)"); ax.legend(fontsize=8)
ax.set_title(f"{prog} size-magnitude locus (black = galaxy bin medians)")
fig.tight_layout(); fig.savefig(f"work/muse_sizeoutliers/results/locus_{prog}.png", dpi=110); plt.close(fig)
print(json.dumps({k: summ[k] for k in ("prog", "n_raw", "n_dedup", "nQ", "real_large", "real_compact", "K1_magshuffle", "K2_sizeshuffle", "K3_star_reservoir_compact", "ranked_large", "ranked_compact")}, indent=1))
