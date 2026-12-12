"""Field C step 5: merge the PS1 and Gaia cones, match PS1 objects to Gaia, and tie the PS1 frame locally to Gaia stars
moved to each star's own PS1 mean epoch (rules A11, TIE / PS1 side; cleaning C1, C2 first part, C5).
usage: [PM_WORKERS=8] 42_kepler_first.py      out: work/pm/kepler1087/gaia_all.parquet, first.parquet, first_stats.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import glob
from scipy.spatial import cKDTree
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087"); AS = np.radians(1 / 3600.)
def xyz(ra, dec):
    a, d = np.radians(ra), np.radians(dec); return np.c_[np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]
G = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT + "/gaia/cone_*.parquet"))], ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)
G["haspm"] = G.astrometric_params_solved.isin([31, 95]) & np.isfinite(G.pmra)
gx = xyz(G.ra.values, G.dec.values); gt = cKDTree(gx)
d2, _ = gt.query(gx, k=2); G["nn"] = (d2[:, 1] / AS).astype(np.float32)
G["tie"] = G.haspm & (G.ruwe < 1.4) & (G.pmra_error < 1) & (G.pmdec_error < 1) & (G.phot_g_mean_mag >= 16) & (G.phot_g_mean_mag <= 20.5) & (G.nn > 3.0)
G.to_parquet(OUT + "/gaia_all.parquet", compression="zstd")
P = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT + "/ps1/cone_*.parquet"))], ignore_index=True).drop_duplicates("objID").reset_index(drop=True)
ncones = len(glob.glob(OUT + "/ps1/cone_*.parquet"))
P["epoch"] = 2000.0 + (P.epochMean - 51544.5) / 365.25
px = xyz(P.raMean.values, P.decMean.values)
# C1
oif = P.objInfoFlag.values.astype(np.int64); qf = P.qualityFlag.values.astype(np.int64)
NO_MEAN, STACK_FOR_MEAN, SOLSYS, TRANS = 0x80000, 0x100000, 0x200, 0x100
nb = sum((P[c].values >= 2).astype(int) for c in ["ng", "nr", "ni", "nz", "ny"])
P["c1"] = ((P.nDetections >= 6) & (nb >= 2) & ((qf & 4) > 0) & ((qf & 128) == 0) & ((oif & (NO_MEAN | STACK_FOR_MEAN | SOLSYS | TRANS)) == 0)
           & (P.raMeanErr > 0) & (P.raMeanErr < 0.15) & (P.decMeanErr > 0) & (P.decMeanErr < 0.15) & (P.epoch > 2009.0) & (P.epoch < 2015.5))
# nearest other PS1 object
pt = cKDTree(px); nn = np.zeros(len(P), np.float32)
for i in range(0, len(P), 500000):
    d, _ = pt.query(px[i:i + 500000], k=2); nn[i:i + 500000] = d[:, 1] / AS
P["nn_ps1"] = nn
# Gaia match: up to 3 Gaia sources within 2.5", each moved to the PS1 object's epoch when it has a motion
K = 3; gsep = np.full(len(P), np.float32(99)); gidx = np.full(len(P), -1, np.int64); n15 = np.zeros(len(P), np.int8); gdE = np.full(len(P), np.nan, np.float32); gdN = gdE.copy()
gra, gdec, gpmra, gpmdec, ghas = G.ra.values, G.dec.values, np.where(G.haspm, G.pmra, 0.0), np.where(G.haspm, G.pmdec, 0.0), G.haspm.values
for i in range(0, len(P), 500000):
    s = slice(i, i + 500000); d, j = gt.query(px[s], k=K, distance_upper_bound=2.5 * AS); ok = np.isfinite(d); j = np.where(ok, j, 0)
    dt = (P.epoch.values[s] - 2016.0)[:, None]; cd = np.cos(np.radians(P.decMean.values[s]))[:, None]
    dE = ((P.raMean.values[s][:, None] - gra[j]) * cd * 3.6e6 - gpmra[j] * dt); dN = ((P.decMean.values[s][:, None] - gdec[j]) * 3.6e6 - gpmdec[j] * dt)
    r = np.where(ok, np.hypot(dE, dN) / 1000., 99.0); b = np.argmin(r, 1); rows = np.arange(len(b))
    gsep[s] = r[rows, b]; gidx[s] = np.where(r[rows, b] < 99, j[rows, b], -1); n15[s] = (r < 1.5).sum(1); gdE[s] = dE[rows, b]; gdN[s] = dN[rows, b]
P["gidx"] = gidx; P["gsep"] = gsep; P["ngaia15"] = n15; P["gdE"] = gdE; P["gdN"] = gdN       # gdE, gdN: PS1 minus Gaia-at-epoch, mas
m = (gsep < 1.0); hp = np.zeros(len(P), bool); hp[m] = ghas[gidx[m]]
P["gclass"] = np.where(gsep >= 1.5, 0, np.where(m & hp, 2, np.where(m, 1, 3))).astype(np.int8)   # 0 none within 1.5", 1 two-parameter, 2 with motion, 3 ambiguous (1.0-1.5")
P["G"] = np.where(gidx >= 0, G.phot_g_mean_mag.values[np.maximum(gidx, 0)], np.nan).astype(np.float32)
# other first-epoch object within 2.0" (C2, first part): another PS1 object, or a Gaia source other than the match
P["c2a"] = (P.nn_ps1 >= 2.0) & (n15 <= 1)
# C5 bright-star vicinity
B = G[G.phot_g_mean_mag < 14]; bright = np.zeros(len(P), bool)
for lo in range(0, len(B), 20000):
    b = B.iloc[lo:lo + 20000]; rr = 8.0 * 10 ** (0.15 * (14 - b.phot_g_mean_mag.values)) * AS
    for lst in pt.query_ball_point(xyz(b.ra.values, b.dec.values), rr): bright[lst] = True
P["bright"] = bright
# tie stars on the PS1 side and the local tie
tie = (gidx >= 0) & (gsep < 0.3) & P.c1.values & (P.nDetections.values >= 10) & (n15 == 1)
tie[tie] &= G.tie.values[gidx[tie]]
P["is_tie"] = tie; ti = np.where(tie)[0]; tt = cKDTree(px[ti]); tE, tN = gdE[ti].astype(float), gdN[ti].astype(float)
KT = 61; oE = np.full(len(P), np.nan, np.float32); oN = oE.copy(); on = np.zeros(len(P), np.int16); osE = oE.copy(); osN = oE.copy()
def tie_chunk(i):
    s = slice(i, min(i + 200000, len(P))); d, j = tt.query(px[s], k=KT, distance_upper_bound=300 * AS); ok = np.isfinite(d) & (d > 1e-12); j = np.where(ok, j, 0)
    c = np.cumsum(ok, 1); ok &= (c <= 60); res = []                # the 60 nearest other than itself
    for comp in (tE, tN):
        v = np.where(ok, comp[j], np.nan); use = ok.copy()
        for it in range(2):
            med = np.nanmedian(np.where(use, v, np.nan), 1); sd = 1.4826 * np.nanmedian(np.abs(np.where(use, v, np.nan) - med[:, None]), 1)
            use = ok & (np.abs(v - med[:, None]) < 3 * np.maximum(sd, 1.0)[:, None])
        n = use.sum(1); res += [np.where(n > 0, np.nansum(np.where(use, v, 0), 1) / np.maximum(n, 1), np.nan).astype(np.float32), sd.astype(np.float32)]
    return i, res[0], res[1], res[2], res[3], use.sum(1).astype(np.int16)
import multiprocessing as mp, warnings; warnings.simplefilter("ignore")
NW = int(os.environ.get("PM_WORKERS", "8"))
with mp.get_context("fork").Pool(NW) as pool:
    for i, a1, a2, a3, a4, a5 in pool.imap_unordered(tie_chunk, range(0, len(P), 200000)):
        s = slice(i, min(i + 200000, len(P))); oE[s] = a1; osE[s] = a2; oN[s] = a3; osN[s] = a4; on[s] = a5
P["tieE"] = oE; P["tieN"] = oN; P["tie_n"] = on; P["tie_sE"] = osE; P["tie_sN"] = osN
P.to_parquet(OUT + "/first.parquet", compression="zstd")
t = tie & (on >= 15)
# control of the query path: Gaia tie-quality stars inside the fetched cones that have a PS1 object at the propagated position
CN = pd.read_csv(OUT + "/cones.csv") if os.path.exists(OUT + "/cones.csv") else pd.read_csv(W + "/kepler1087/cones.csv")
CN = CN[[os.path.exists("%s/ps1/cone_%03d.parquet" % (OUT, c)) for c in CN.cone]]
dc, _ = cKDTree(xyz(CN.ra.values, CN.dec.values)).query(gx); inside = G.tie.values & (dc < np.radians(0.49))
hit = np.zeros(len(G), bool); hit[gidx[(gidx >= 0) & (gsep < 0.3)]] = True; ctl_n = int(inside.sum()); ctl_hit = int((inside & hit).sum())
txt = ["first-epoch table (field C): %d PS1 cones merged, %d PS1 objects (nDetections >= 5), %d Gaia DR3 sources" % (ncones, len(P), len(G)),
       "Gaia solution types: %s" % G.astrometric_params_solved.value_counts().to_dict(),
       "PS1 mean epoch: median %.2f, 5-95%% %.2f-%.2f" % (P.epoch.median(), P.epoch.quantile(0.05), P.epoch.quantile(0.95)),
       "C1 pass %d (%.3f); isolated (C2 first part) %d; bright-star vicinity %d" % (P.c1.sum(), P.c1.mean(), P.c2a.sum(), bright.sum()),
       "Gaia class: none within 1.5\" %d, two-parameter %d, with motion %d, ambiguous %d" % tuple((P.gclass == k).sum() for k in (0, 1, 2, 3)),
       "control of the PS1 query path: %d of %d Gaia tie-quality stars (G 16-20.5, isolated) inside the fetched cones have a PS1 object within 0.3\" of the Gaia position moved to the PS1 epoch (%.4f); PS1 tie stars %d" % (ctl_hit, ctl_n, ctl_hit / max(ctl_n, 1), tie.sum()),
       "PS1 minus Gaia-at-epoch for tie stars, before the local tie: median (%.1f, %.1f) mas, robust scatter (%.1f, %.1f) mas" % (np.median(tE), np.median(tN), mad_sigma(tE), mad_sigma(tN)),
       "after the local tie (leave-one-out): robust scatter (%.1f, %.1f) mas; local tie value scatter over the field (%.1f, %.1f) mas; objects with < 15 tie stars: %d" %
       (mad_sigma((gdE - oE)[t]), mad_sigma((gdN - oN)[t]), mad_sigma(oE[np.isfinite(oE)]), mad_sigma(oN[np.isfinite(oN)]), (on < 15).sum())]
open(OUT + "/first_stats.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
