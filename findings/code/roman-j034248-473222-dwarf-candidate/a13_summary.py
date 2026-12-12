"""Collect the numbers quoted in the report into work/dwarfgal/SUMMARY.txt (every number comes from a file made by the
other scripts).  usage: a13_summary.py"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, glob, json, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore"); sys.path.insert(0, "code/dwarfgal"); import dwlib
W = dwlib.W; L = []
def P(s=""): L.append(s); print(s)
def lim50(g, col):
    """mean surface brightness at which the recovered fraction falls through 0.5 (linear interpolation, faintest crossing)"""
    g = g.sort_values("mu"); mu = g.mu.values; c = g[col].values; out = np.nan
    for i in range(len(mu) - 1):
        if c[i] >= 0.5 > c[i + 1]: out = mu[i] + (c[i] - 0.5) / (c[i] - c[i + 1]) * (mu[i + 1] - mu[i])
    return out
FIELDS = [("FornaxA", "f158", "01001001003001", 1060), ("N1433", "f158", "03032001001001", 1089), ("C1061", "f158", "01001001006001", 1061), ("COSMOS", "f158", "01001001002001", 1049)]
D = pd.read_parquet(W + "/hosts/detectors.parquet")
P("CHANNEL A (diffuse light)")
for tag, filt, vis, prog in FIELDS:
    DM = "%s/%s/mos_%s_%s" % (W, tag, filt, vis); fl = sorted(glob.glob(DM + "/*_mosaic.npz"))
    if not fl: P("%s: not processed" % tag); continue
    area = 0.0; res = []
    for f in fl:
        M = np.load(f, allow_pickle=True); b = M["b16"]; r = b - M["bg"]; area += np.isfinite(b).sum() * 0.88 ** 2 / 3600 ** 2; res.append(r[np.isfinite(r)][::7])
    res = np.concatenate(res); sig = 1.4826 * np.median(np.abs(res - np.median(res))); mu1 = dwlib.ab_sb(sig); mu3 = dwlib.ab_sb(3 * sig / (10 / 0.88))
    d = D[D.visit.astype(str).str.endswith(vis) & D.prog.astype(str).str.contains(str(prog))]; ne = d.exp.nunique(); et = d.exptime.median()
    P("%s  detection image %s visit %s: %d exposures of %.0f s; %d projection regions; area with data %.3f deg2; 1 sigma per 0.88 arcsec block %.2f AB mag/arcsec2; 3 sigma in 10x10 arcsec %.2f" % (tag, filt.upper(), vis, ne, et, len(fl), area, mu1, mu3))
    T = "%s/%s" % (W, tag)
    if os.path.exists(T + "/cutflow.csv"):
        c = pd.read_csv(T + "/cutflow.csv"); P("   cut flow (S/N >= 5 detections -> A4 -> A5 -> A6 -> A7a -> A7b): " + " | ".join("%s: %d, %d, %d, %d, %d, %d" % (r.version.replace("b16", "real").replace("inj16_0", "with injections").replace("neg", "sign-inverted"), r.n_det, r.A4, r.A4_A5, r.A4_A5_A6, r.A4_A5_A6_A7a, r["all"]) for _, r in c.iterrows()))
    if os.path.exists(T + "/inj_recovery.csv"):
        I = pd.read_csv(T + "/inj_recovery.csv"); U = I[I.covered & ~I.real_near]
        for s in (5, 7):
            U2 = U.assign(ok=U.det & U.A4 & (U.snr >= s), okall=U.det & U.pass_all & (U.snr >= s)); g = U2.groupby(["re", "mu"]).agg(ok=("ok", "mean"), okall=("okall", "mean"), n=("ok", "size")).reset_index()
            P("   injections used %d (of %d); 50%% limit <mu>e(F158) for S/N >= %d and A4, per Re 2/4/8/16 arcsec: %s ; with A5-A7 as well: %s ; plateau (mu 23-24) with A5-A7: %s" % (len(U), len(I), s, ", ".join("%.1f" % lim50(g[g.re == r], "ok") for r in (2, 4, 8, 16)), ", ".join("%.1f" % lim50(g[g.re == r], "okall") for r in (2, 4, 8, 16)), ", ".join("%.2f" % g[(g.re == r) & (g.mu <= 24)].okall.mean() for r in (2, 4, 8, 16))))
    if os.path.exists(T + "/fits_b16.csv"):
        F = pd.read_csv(T + "/fits_b16.csv"); cc = pd.read_csv(T + "/cand_b16.csv"); F = F[F.id.isin(cc.id[cc.pass_all])]; P("   fits: %d detections passing A4-A7 fitted; %d pass A8; %d on the vetting list (amendment 9)" % (len(F), int(F.A8.sum()), len(pd.read_csv(T + "/vet_list.csv")) if os.path.exists(T + "/vet_list.csv") else -1))
    if os.path.exists(T + "/vet_class.csv"):
        K = pd.read_csv(T + "/vet_class.csv"); X = pd.read_csv(T + "/vet_xmatch.csv").set_index("id"); Dd = K[K.cls == "D"]
        P("   visual classes: " + ", ".join("%s %d" % (k, v) for k, v in K.cls.value_counts().items()) + " ; class D: %d, of which catalogued %d, uncatalogued %d (%s)" % (len(Dd), int((X.loc[Dd.id, "n_dwarf_cat"] + X.loc[Dd.id, "n_ned"] > 0).sum()), int((X.loc[Dd.id, "n_dwarf_cat"] + X.loc[Dd.id, "n_ned"] == 0).sum()), ", ".join(Dd.id[(X.loc[Dd.id, "n_dwarf_cat"] + X.loc[Dd.id, "n_ned"] == 0).values]) or "none"))
        P("   class D per deg2 on the vetting list: %.1f (all), %.1f (in no dwarf/LSB catalogue), %.1f (in no dwarf/LSB catalogue and not in NED)" % (len(Dd) / area, int((X.loc[Dd.id, "n_dwarf_cat"] == 0).sum()) / area, int((X.loc[Dd.id, "n_dwarf_cat"] + X.loc[Dd.id, "n_ned"] == 0).sum()) / area))
        if os.path.exists(T + "/vet_note.txt"): P("   " + open(T + "/vet_note.txt").read().strip())
    if os.path.exists(T + "/known_recovery_summary.txt"): P("   " + open(T + "/known_recovery_summary.txt").read().strip().replace("\n", "\n   "))
    for f in glob.glob(T + "/diffuse_survival_*_summary.csv"):
        S = pd.read_csv(f); P("   diffuse-light survival through masking and the 92 arcsec background (median over mu, per Re 2/4/8/16): " + ", ".join("%.2f" % S[S.re == r]["median"].median() for r in (2, 4, 8, 16)))
    if os.path.exists(T + "/inj_fit_errors.csv"):
        E = pd.read_csv(T + "/inj_fit_errors.csv"); e = E[(E.re == 4) & (E.mu == 25)]
        if len(e): e = e.iloc[0]; P("   fit errors from injections at Re 4 arcsec, <mu>e 25: total magnitude %+.2f (%+.2f to %+.2f); Re ratio %.2f (%.2f to %.2f); <mu>e %+.2f (%+.2f to %+.2f); n = %d" % (e.dm_med, e.dm_lo, e.dm_hi, e.re_ratio_med, e.re_ratio_lo, e.re_ratio_hi, e.dmu_med, e.dmu_lo, e.dmu_hi, e.n_fit_ok))
cv = W + "/FornaxA/coadd_vs_exposure.txt"
if os.path.exists(cv): P("coadd against single exposures (a19, catalogued Fornax dwarfs): " + [l for l in open(cv) if l.startswith("all ")][0].strip())
P(); P("CHANNEL B (resolved red giants, NGC 300)")
O = W + "/n300"; M = pd.read_parquet(O + "/merged.parquet", columns=["m158", "r_arcmin", "exptime"]); P("merged catalogue rows %d; exposure time per cell (s) 5/50/95%%: %s" % (len(M), np.round(np.percentile(M.exptime, [5, 50, 95])).tolist()))
P(open(O + "/b0_v2_numbers.txt").read().split("\n")[0]); P(open(O + "/b0_v2_numbers.txt").read().split("\n")[1])
for lab in ("", "_bright", "_deep90", "_bright90"):
    if not os.path.exists(O + "/thresholds%s.json" % lab): continue
    t = json.load(open(O + "/thresholds%s.json" % lab)); R = pd.read_csv(O + "/overdensities%s.csv" % lab); c = pd.read_csv(O + "/completeness_b%s.csv" % lab).set_index("rh_pc"); lg = open(O + "/b03%s.log" % (lab if lab else "_v3_deep")).read() if os.path.exists(O + "/b03%s.log" % (lab if lab else "_v3_deep")) else ""
    rms = [l for l in lg.split("\n") if "rms of z" in l]; h = R[R.region == "halo"] if len(R) else R
    def n50(row):
        ns = np.array([float(x) for x in row.index]); v = row.values.astype(float); i = np.where(v >= 0.5)[0]; return ns[i[0]] if len(i) else np.nan
    P("pass '%s': red giants %d; halo area %.3f deg2, disc area %.3f; thresholds (12, 24, 48 arcsec) %s; halo peaks above threshold %d (%d flagged near a star); %s" % (lab.strip("_") or "deep", t["n_rgb"], t["halo_area_deg2"], t["disc_area_deg2"], np.round(t["thr"], 2).tolist(), len(h), int(h.near_star.sum()) if "near_star" in h else -1, rms[0].strip() if rms else ""))
    P("     smallest injected star count recovered at >= 50%%, per half-light radius 50/100/200/400 pc: %s ; at >= 90%%: %s" % (", ".join("%g" % n50(c.loc[r]) for r in c.index), ", ".join("%g" % (lambda row: (lambda ns, v: ns[np.where(v >= 0.9)[0][0]] if (v >= 0.9).any() else np.nan)(np.array([float(x) for x in row.index]), row.values.astype(float)))(c.loc[r]) for r in c.index)))
P(open(O + "/lum_scale.txt").read().strip())
import importlib; b03 = None
MM = pd.read_parquet(O + "/merged.parquet"); p = json.load(open(O + "/b0_params.json")); col = MM.m062 - MM.m158; rid = np.interp(MM.m158 - p["trgb"], p["ridge_dm"], p["ridge_col"])
st = (MM.sep_062 < 0.1) & (MM.is_extended_158 == False) & (MM.conc > p["conc_lo"]) & (MM.conc < p["conc_hi"]) & (MM.fluxfrac_radius_50_158 < p["ffr50_max"]) & (col > rid - p["blue_w"]) & (col < rid + p["red_w"]) & (MM.r_arcmin > 14)
nd = (st & (MM.m158 > p["trgb"] + p["dm_bright"]) & (MM.m158 < p["trgb"] + 3.0)).sum(); nb = (st & (MM.m158 > p["trgb"] + p["dm_bright"]) & (MM.m158 < p["trgb"] + 1.5)).sum()
P("beyond 14 arcmin: red giants in the deep box %d, in the bright box %d, ratio %.3f (a dwarf with N stars in the bright box has about N / %.3f in the deep box)" % (nd, nb, nb / nd, nb / nd))
open(W + "/SUMMARY.txt", "w").write("\n".join(L) + "\n")
# channel-B depth as an approximate luminosity (fuel-consumption scale of b05; bright-box counts converted to deep-box counts)
per = float(open(O + "/lum_scale.txt").read().split("luminosity: ")[1].split()[0]); L2 = []
for lab, fac in (("_deep90", 1.0), ("_bright90", nb / nd)):
    c = pd.read_csv(O + "/completeness_b%s.csv" % lab).set_index("rh_pc"); out = []
    for r in c.index:
        ns = np.array([float(x) for x in c.columns]); v = c.loc[r].values.astype(float); i = np.where(v >= 0.5)[0]
        out.append("rh %g pc: N = %g -> M_V about %.1f" % (r, ns[i[0]], 4.83 - 2.5 * np.log10(ns[i[0]] / fac / per)) if len(i) else "rh %g pc: not reached" % r)
    L2.append("pass '%s', 50%% recovery: " % lab.strip("_") + "; ".join(out))
K = pd.read_csv(W + "/known/N300_known.csv"); L2.append("catalogued objects in the NGC 300 field list, per source: " + ", ".join("%s %d" % (k, v) for k, v in K.source.value_counts().items()) + " ; the nearby-galaxy catalogues list only NGC 300 itself, so there is no catalogued resolved satellite in the footprint to recover; the DES and SMUDGes objects are diffuse galaxies and were not tested (the NGC 300 field was not searched for diffuse light)")
for l in L2: print(l)
open(W + "/SUMMARY.txt", "a").write("\n".join(L2) + "\n")
