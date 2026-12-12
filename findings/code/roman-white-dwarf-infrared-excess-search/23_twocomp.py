"""Two-component description of the flagged objects (written and run AFTER unblinding; a characterisation, not part of the decision rules).
Data: Gaia G, BP, RP and the Roman filter fluxes (Roman divided by exp(delta_f) of the white-dwarf ensemble calibration C2, "fit" kind).
Model: S_wd x [pure-hydrogen white dwarf of temperature T, log g, reddened with the catalogue A_V]  +  a second source, either
  (a) a dwarf of the Pecaut & Mamajek sequence (colours fixed by its type; flux scale free, expressed as the distance at which the mean
      sequence would give that flux), or (b) a blackbody (temperature and scale free), or (c) nothing.
T is fixed at a published spectroscopic value when one is given on the command line, else free (5000-80000 K).
Errors: statistical, plus 2% (Gaia, F062, F087) or the filter's sigma_sys with a 3% floor (infrared filters) in quadrature.
usage: 23_twocomp.py <iwd>[:Teff:logg] ...   -> work/wd/twocomp.csv, work/wd/twocomp_<iwd>.png"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, json, pickle, re
import wdmodel as wm
from wdexcess import *
from wdsyn import synth_fnu, planck_flam
from scipy.optimize import nnls
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
st = pickle.load(open(W + "/excess_state.pkl", "rb")); C = st["C"]; T = pd.read_csv(W + "/wd_table.csv").set_index("iwd")
L = open(W + "/ext/mamajek_EEM_dwarf.txt").read().split("\n"); ver = [l for l in L if "Version" in l][0].strip("# "); h = [i for i, l in enumerate(L) if l.startswith("#SpT")]; cols = L[h[0]].replace("#", "").split(); seq = []
def num(x):
    try: return float(x.rstrip(":"))
    except Exception: return np.nan
for l in L[h[0] + 1:h[1]]:
    p = l.split()
    if len(p) < len(cols) - 1 or not re.match(r"^[KMLT]\d", p[0]): continue
    r = dict(zip(cols, p)); seq.append(dict(spt=r["SpT"].replace("V", ""), MG=num(r["M_G"]), G_RP=num(r["G-Rp"]), BP_RP=num(r["Bp-Rp"]), MJ=num(r["M_J"]), JH=num(r["J-H"]), HK=num(r["H-Ks"]), MK=num(r["M_Ks"])))
seq = pd.DataFrame(seq); seq = seq[np.isfinite(seq.MJ) & np.isfinite(seq.MK) & np.isfinite(seq.MG) & np.isfinite(seq.G_RP)].reset_index(drop=True); seq["MH"] = np.where(np.isfinite(seq.JH), seq.MJ - seq.JH, seq.MK + seq.HK)
lam = dict(G=wm.PIVOT["G"], RP=wm.PIVOT["RP"], BP=wm.PIVOT["BP"], J=wm.PIVOT["J2"], H=wm.PIVOT["H2"], K=wm.PIVOT["K2"]); ip = lambda l, l1, f1, l2, f2: float(np.exp(np.log(f1) + np.log(l / l1) / np.log(l2 / l1) * (np.log(f2) - np.log(f1))))
def comp10(s):
    """fluxes (nJy) at 10 pc in Gaia bands and Roman filters"""
    fJ, fH, fK = [float(ab2njy(M + wm.V2AB[b])) for M, b in ((s.MJ, "J2"), (s.MH, "H2"), (s.MK, "K2"))]; fG = float(ab2njy(s.MG + wm.V2AB["G"])); fR = float(ab2njy(s.MG - s.G_RP + wm.V2AB["RP"]))
    c = dict(G=fG, RP=fR, f062=fG, f087=ip(PIV["f087"], lam["RP"], fR, lam["J"], fJ), f106=ip(PIV["f106"], lam["RP"], fR, lam["J"], fJ), f129=fJ, f146=ip(PIV["f146"], lam["J"], fJ, lam["H"], fH), f158=fH, f184=ip(PIV["f184"], lam["H"], fH, lam["K"], fK), f213=fK)
    c["BP"] = float(ab2njy(s.MG - s.G_RP + s.BP_RP + wm.V2AB["BP"])) if np.isfinite(s.BP_RP) else 0.0
    return c
lamg = np.geomspace(3000, 60000, 2500)
def bbvec(Tb, bands): return np.array([synth_fnu(lamg, np.pi * planck_flam(lamg, Tb), b.upper() if b.startswith("f") else b) for b in bands])
rows = []
for arg in sys.argv[1:]:
    a = arg.split(":"); i = int(a[0]); Tsp = float(a[1]) if len(a) > 1 else None; lgsp = float(a[2]) if len(a) > 2 else None
    o = st["objs"][i]; w = o["w"]; av = float(np.nan_to_num(w.get("meanAV", 0.0))); lg = lgsp if lgsp is not None else (float(np.clip(w["loggH"], 7.0, 9.0)) if np.isfinite(w.get("loggH", np.nan)) else 8.0)
    bands = [b for b in ("BP", "G", "RP") if b in o["gaia"]] + [f for f in ALLF if f in o["flux"]]; dat = []; sig = []
    for b in bands:
        if b in o["gaia"]: dat.append(o["gaia"][b][0]); sig.append(np.hypot(o["gaia"][b][1], 0.02 * o["gaia"][b][0]))
        else:
            d = const_get(C, "delta", b, "fit", 0.0); f = o["flux"][b] / np.exp(d); sy = 0.02 if b in ANCH else max(0.03, const_get(C, "sys", b, "fit", 0.03)); dat.append(f); sig.append(f * np.hypot(o["err"][b] / o["flux"][b], sy))
    dat = np.array(dat); sig = np.array(sig); n = len(dat)
    def wdvec(lnT): return np.array([model_rel(b.upper() if b.startswith("f") else b, lnT, lg, av, "DA") for b in bands])
    def fit(lnT, second):
        A = np.column_stack([wdvec(lnT)] + ([second] if second is not None else [])) / sig[:, None]; x, rn = nnls(A, dat / sig); return rn ** 2, x
    tgrid = [np.log(Tsp)] if Tsp else list(np.linspace(np.log(5000), np.log(80000), 90)); res = {}
    best = min(((fit(t, None)[0], t) for t in tgrid)); res["wd_only"] = dict(chi2=best[0], T=float(np.exp(best[1])), dof=n - (1 if Tsp else 2))
    bc = None
    for s in seq.itertuples():
        c = comp10(s); v = np.array([c[b] for b in bands])
        for t in tgrid:
            c2, x = fit(t, v)
            if bc is None or c2 < bc[0]: bc = (c2, s.spt, t, x, v)
    dcomp = 10.0 / np.sqrt(bc[3][1]) if bc[3][1] > 0 else np.inf; res["wd_plus_dwarf"] = dict(chi2=bc[0], spt=bc[1], T=float(np.exp(bc[2])), dof=n - (2 if Tsp else 3), dist_pc_of_mean_sequence_dwarf=float(dcomp))
    # range of types within delta chi2 < 4 of the best
    ok = []
    for s in seq.itertuples():
        c = comp10(s); v = np.array([c[b] for b in bands]); c2 = min(fit(t, v)[0] for t in tgrid)
        if c2 < bc[0] + 4: ok.append(s.spt)
    res["wd_plus_dwarf"]["types_within_dchi2_4"] = [ok[0], ok[-1]] if ok else None
    bb = None
    for Tb in np.arange(600, 5001, 100):
        v = bbvec(Tb, bands)
        for t in tgrid:
            c2, x = fit(t, v)
            if bb is None or c2 < bb[0]: bb = (c2, Tb, t, x, v)
    res["wd_plus_blackbody"] = dict(chi2=bb[0], T_bb=int(bb[1]), T=float(np.exp(bb[2])), dof=n - (3 if Tsp else 4))
    dist = w.get("rgeo", np.nan); plx = w.get("Plx", np.nan); epl = w.get("e_Plx", np.nan)
    if bb[3][1] > 0 and np.isfinite(dist):      # blackbody radius at the catalogue distance: f_nu = pi B_nu (R/d)^2  -> scale x = (R/d)^2 in cgs / 1e-32 erg (nJy)
        R_cm = np.sqrt(bb[3][1] * 1e-32) * dist * 3.0857e18; res["wd_plus_blackbody"]["radius_Rsun_at_catalogue_distance"] = float(R_cm / 6.957e10)
    wdm = bc[3][0] * wdvec(bc[2]); cm = bc[3][1] * bc[4]
    r = dict(iwd=i, wd=w["WDJname"], T_fixed=Tsp, logg=lg, n_bands=n, bands=" ".join(bands), plx=plx, e_plx=epl, dist_rgeo_pc=dist, dist_plx_lo=1000 / (plx + epl) if plx + epl > 0 else np.nan, dist_plx_hi=1000 / (plx - epl) if plx - epl > 0 else np.inf, sequence=ver)
    for k, v in res.items():
        for kk, vv in v.items(): r[k + "." + kk] = vv if not isinstance(vv, list) else " to ".join(vv)
    for b, d_, s_, a_, c_ in zip(bands, dat, sig, wdm, cm): r["obs_" + b] = d_; r["err_" + b] = s_; r["wdmodel_" + b] = a_; r["dwarf_" + b] = c_
    rows.append(r); print(json.dumps({k: v for k, v in r.items() if not k.startswith(("obs_", "err_", "wdmodel_", "dwarf_"))}, indent=1, default=str))
    fig, ax = plt.subplots(figsize=(7.2, 4.6)); x = [wm.PIVOT[b.upper() if b.startswith("f") else b] / 1e4 for b in bands]; k = np.argsort(x); x = np.array(x)[k]
    ax.errorbar(x, dat[k] / 1e3, yerr=sig[k] / 1e3, fmt="o", color="k", ms=4, label="Gaia G, BP, RP and Roman (calibrated)", zorder=5); ax.plot(x, wdm[k] / 1e3, "-", color="C0", label="white dwarf model, %.0f K%s" % (np.exp(bc[2]), " (published, fixed)" if Tsp else " (fitted)"))
    ax.plot(x, cm[k] / 1e3, "--", color="C3", label="%s dwarf of the mean sequence, scale free" % bc[1]); ax.plot(x, (wdm + cm)[k] / 1e3, "-", color="0.5", lw=1, label="sum")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("pivot wavelength (micron)"); ax.set_ylabel("flux density (microJy)"); ax.set_xticks([0.5, 0.7, 1.0, 1.5, 2.0]); ax.set_xticklabels(["0.5", "0.7", "1.0", "1.5", "2.0"]); ax.set_title("%s" % w["WDJname"], fontsize=10); ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(W + "/twocomp_%d.png" % i, dpi=110); plt.close(fig)
pd.DataFrame(rows).to_csv(W + "/twocomp.csv", index=False)
