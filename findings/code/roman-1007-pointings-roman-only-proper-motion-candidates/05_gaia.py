import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
W = "work/muse_1007pmroman"
F = pd.read_csv(W + "/pm_all.csv")
pas = pd.read_csv(W + "/passers.csv")
print("passers pre-gaia", len(pas), flush=True)
def yr_of_mjd(m): return 2000.0 + (m - 51544.5) / 365.25
med_epoch = float(np.median(yr_of_mjd((F.tE.values + F.tL.values) / 2)))
print("median roman epoch", med_epoch, flush=True)
def propagate(ra, dec, pmra, pmdec, ref, epoch):
    dt = epoch - ref
    pmra = np.where(np.isfinite(pmra), pmra, 0.0); pmdec = np.where(np.isfinite(pmdec), pmdec, 0.0)
    return ra + (pmra * dt) / (np.cos(np.radians(dec)) * 3600000.0), dec + (pmdec * dt) / 3600000.0
def tree_xyz(ra, dec):
    th = np.radians(dec); ph = np.radians(ra)
    return np.c_[np.cos(th) * np.cos(ph), np.cos(th) * np.sin(ph), np.sin(th)]
def match2(g_ra_p, g_dec_p, q_ra, q_dec):
    tr = cKDTree(tree_xyz(g_ra_p, g_dec_p))
    dist, idx = tr.query(tree_xyz(q_ra, q_dec), k=2, workers=1)
    return dist * 206264.806, idx
cols4 = ["source_id", "ra", "dec", "pmra", "pmra_error", "pmdec", "pmdec_error", "parallax", "phot_g_mean_mag", "ref_epoch"]
g4 = pd.read_csv("work/muse_kepgaia4new/gaia/gaia4_1087.csv", usecols=cols4)
print("DR4 rows", len(g4), flush=True)
ref4 = np.where(np.isfinite(g4.ref_epoch.values), g4.ref_epoch.values, 2017.5)
ra4p, dec4p = propagate(g4.ra.values, g4.dec.values, g4.pmra.values, g4.pmdec.values, ref4, med_epoch)
box = (g4.ra.values >= 293.0) & (g4.ra.values <= 295.8) & (g4.dec.values >= 45.2) & (g4.dec.values <= 47.5)
g4b = g4[box].reset_index(drop=True); ra4p, dec4p = ra4p[box], dec4p[box]
print("DR4 box rows", len(g4b), flush=True)
dist, idx = match2(ra4p, dec4p, pas.ra_c.values, pas.dec_c.values)
g4b = g4b.reset_index(drop=True)
for c in ["source_id", "pmra", "pmra_error", "pmdec", "pmdec_error", "parallax", "phot_g_mean_mag"]:
    pas["dr4_" + c] = g4b[c].values[idx[:, 0]]
pas["dr4_d1"] = dist[:, 0]; pas["dr4_d2"] = dist[:, 1]
try:
    g3 = pd.read_parquet("work/pm/kepler1087/gaia_all.parquet",
                         columns=["source_id", "ra", "dec", "pmra", "pmdec", "pmra_error", "pmdec_error", "parallax", "phot_g_mean_mag"])
    g3 = g3.drop_duplicates("source_id")
    box3 = (g3.ra.values >= 293.0) & (g3.ra.values <= 295.8) & (g3.dec.values >= 45.2) & (g3.dec.values <= 47.5)
    g3b = g3[box3].reset_index(drop=True)
    ra3p, dec3p = propagate(g3b.ra.values, g3b.dec.values, g3b.pmra.values, g3b.pmdec.values, 2016.0, med_epoch)
    dist3, idx3 = match2(ra3p, dec3p, pas.ra_c.values, pas.dec_c.values)
    pas["dr3_d1"] = dist3[:, 0]; pas["dr3_d2"] = dist3[:, 1]
    pas["dr3_source_id"] = g3b.source_id.values[idx3[:, 0]]
    pas["dr3_pmra"] = g3b.pmra.values[idx3[:, 0]]; pas["dr3_pmdec"] = g3b.pmdec.values[idx3[:, 0]]
    print("DR3 box rows", len(g3b), flush=True)
except Exception as e:
    print("DR3 FAILED", repr(e), flush=True); pas["dr3_d1"] = np.nan
def verdict(r):
    if np.isfinite(r.dr4_d2) and r.dr4_d2 < 1.0: return "AMBIGUOUS"
    if r.dr4_d1 < 1.0:
        if not (np.isfinite(r.dr4_pmra) and np.isfinite(r.dr4_pmdec)): return "NOPM"
        bE = max(3 * np.sqrt(r.s_pmE ** 2 + (r.dr4_pmra_error if np.isfinite(r.dr4_pmra_error) else 0) ** 2), 60.0)
        bN = max(3 * np.sqrt(r.s_pmN ** 2 + (r.dr4_pmdec_error if np.isfinite(r.dr4_pmdec_error) else 0) ** 2), 60.0)
        if abs(r.pmE - r.dr4_pmra) <= bE and abs(r.pmN - r.dr4_pmdec) <= bN: return "CONSISTENT"
        return "INCONSISTENT"
    return "ABSENT"
pas["gaia_verdict"] = pas.apply(verdict, axis=1)
pas["headline"] = pas.iso & (pas.nE >= 2) & (pas.nL >= 2)
# pm list dedupe (Roman-epoch positions rra/rdec)
try:
    pml = pd.read_csv("work/pm/kepler1087/products/kepler_candidates.csv", usecols=["name", "rra", "rdec", "pmE", "pmN", "mu"])
    tr = cKDTree(tree_xyz(pml.rra.values, pml.rdec.values))
    dd, ii = tr.query(tree_xyz(pas.ra_c.values, pas.dec_c.values), k=1, workers=1)
    pas["pm_sep"] = dd * 206264.806; pas["pm_name"] = pml.name.values[ii]; pas["pm_mu"] = pml.mu.values[ii]
except Exception as e:
    print("pm dedupe failed", repr(e), flush=True); pas["pm_sep"] = np.nan
# keppmroman passer dedupe
try:
    kp = pd.read_csv("work/muse_keppmroman/passers_gaia.csv", usecols=["ra_med_c", "dec_med_c"])
    tr = cKDTree(tree_xyz(kp.ra_med_c.values, kp.dec_med_c.values))
    dd, ii = tr.query(tree_xyz(pas.ra_c.values, pas.dec_c.values), k=1, workers=1)
    pas["kep_sep"] = dd * 206264.806
except Exception as e:
    print("kep dedupe failed", repr(e), flush=True); pas["kep_sep"] = np.nan
pas["unknown_cand"] = pas.headline & pas.gaia_verdict.isin(["ABSENT", "NOPM"]) & (pas.pm_sep >= 2.0) & (pas.kep_sep >= 2.0)
pas.to_csv(W + "/passers_gaia.csv", index=False)
print(pas.gaia_verdict.value_counts().to_dict(), "headline", int(pas.headline.sum()), "unknown_cand", int(pas.unknown_cand.sum()), flush=True)
print(pas.sort_values("S", ascending=False)[["cluster", "ra_c", "dec_c", "mag_med", "pmE", "pmN", "mu", "S", "headline", "gaia_verdict", "dr4_d1"]].head(40).to_string(), flush=True)
# positive control: DR4 hi-PM matched to eligible clusters
g4c = g4b.copy()
g4c["mu_g"] = np.hypot(g4c.pmra.values, g4c.pmdec.values)
with np.errstate(divide="ignore", invalid="ignore"):
    g4c["sn_g"] = np.sqrt((g4c.pmra.values / g4c.pmra_error.values) ** 2 + (g4c.pmdec.values / g4c.pmdec_error.values) ** 2)
hi = g4c[(g4c.mu_g >= 300) & (g4c.sn_g >= 5)]
print("DR4 hiPM in box", len(hi), flush=True)
hir, hid = propagate(hi.ra.values, hi.dec.values, hi.pmra.values, hi.pmdec.values, 2017.5, med_epoch)
tr = cKDTree(tree_xyz(F.ra_c.values, F.dec_c.values))
dd, ii = tr.query(tree_xyz(hir, hid), k=1, workers=1)
hit = (dd * 206264.806) < 1.0
pc = F.iloc[ii[hit]].copy(); pc["g_pmra"] = hi.pmra.values[hit]; pc["g_pmdec"] = hi.pmdec.values[hit]; pc["g_mu"] = hi.mu_g.values[hit]
pc["gatepass"] = (pc.S >= 6) & (pc.mu >= 250) & (pc.group_mad_max <= 60) & (pc.iso) & (pc.nE >= 2) & (pc.nL >= 2)
pc.to_csv(W + "/positive_control.csv", index=False)
agree = ""
if len(pc):
    dE = pc.pmE.values - pc.g_pmra.values; dN = pc.pmN.values - pc.g_pmdec.values
    agree = "agreeE med %.1f mad %.1f agreeN med %.1f mad %.1f" % (
        np.median(dE), 1.4826 * np.median(np.abs(dE - np.median(dE))),
        np.median(dN), 1.4826 * np.median(np.abs(dN - np.median(dN))))
with open(W + "/05_summary.txt", "w") as f:
    f.write("median epoch %.4f verdicts %s headline %d unknown_cand %d\n" %
            (med_epoch, pas.gaia_verdict.value_counts().to_dict(), int(pas.headline.sum()), int(pas.unknown_cand.sum())))
    f.write("DR4 box %d DR3 %s hiPM %d matched_eligible %d gatepass %d %s\n" %
            (len(g4b), ("dr3_d1" in pas.columns), len(hi), len(pc), int(pc.gatepass.sum()) if len(pc) else 0, agree))
print("GAIA DONE", flush=True)
