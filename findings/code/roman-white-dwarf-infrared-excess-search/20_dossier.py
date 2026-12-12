"""Dossier of one object after unblinding: Roman fluxes against the photosphere, archival infrared photometry (IRSA 2MASS / AllWISE / CatWISE,
ESO VHS), SIMBAD objects within 30 arcsec, the simplest descriptions of the excess (a companion of the Pecaut & Mamajek dwarf sequence at the
white dwarf's distance; a blackbody), and an SED figure.  usage: 20_dossier.py <iwd> [outdir]
Outside queries send only the catalogued Gaia position of the object. Every query is logged; failures are reported as failures."""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, json, pickle, re
import wdmodel as wm
from wdexcess import *
from wdq import tap
from wdarch import cone
from wdsyn import synth_fnu, planck_flam
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
SIM = "https://simbad.harvard.edu/simbad/sim-tap/sync"
def dossier(iwd, outdir):
    os.makedirs(outdir, exist_ok=True); T = pd.read_csv(W + "/wd_table.csv").set_index("iwd"); F = pd.read_csv(W + "/wd_filter.csv"); F = F[F.iwd == iwd].set_index("filt"); t = T.loc[iwd]
    st = pickle.load(open(W + "/excess_state.pkl", "rb")); o = st["objs"][iwd]; C = st["C"]; w = o["w"]
    P = predict_one(w, o["flux"], o["err"], o["gaia"], C["d0"], C["s0"], allow_fit=True); out = dict(iwd=int(iwd), wd=t.wd, gaia=str(t.gaia), ra=float(t.ra), dec=float(t.dec), G=float(t.G), table_row={k: (None if isinstance(v, float) and not np.isfinite(v) else v) for k, v in t.to_dict().items()})
    out["roman"] = F.reset_index()[["filt", "flux", "err", "ab", "pred", "sig_pred", "frac_excess", "A", "B", "anchor", "n_used", "n_visit", "sep", "frac_ext", "q04", "star_q04", "progs"]].to_dict("records")
    # archival
    arch = cone(float(t.ra), float(t.dec), float(w["pmRA"]), float(w["pmDE"]), radius=6.0, tag=str(iwd)); out["archival"] = {}
    for k, (d, s) in arch.items():
        out["archival"][k] = dict(status=s, rows=None if d is None else d.round(4).to_dict("records"))
        if d is not None: d.to_csv("%s/archival_%s_%d.csv" % (outdir, k, iwd), index=False)
    d, s = tap(SIM, "SELECT main_id, ra, dec, otype, sp_type, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', %.7f, %.7f)) * 3600 AS sep FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.7f, %.7f, %.6f)) = 1 ORDER BY sep" % (t.ra, t.dec, t.ra, t.dec, 30.0 / 3600), tag="simbad 30 arcsec %d" % iwd, timeout=120)
    out["simbad_30arcsec"] = dict(status=s, rows=None if d is None else d.to_dict("records"))
    # excess fluxes (observed - photosphere, both on the calibrated scale)
    ex = {}; eex = {}
    for f in ALLF:
        if f in F.index:
            dl = float(np.log(F.loc[f, "flux"] / F.loc[f, "pred"]) - np.log1p(F.loc[f, "frac_excess"])); ph = F.loc[f, "pred"] * np.exp(dl)      # photosphere on the observed scale (delta applied)
            ex[f] = float(F.loc[f, "flux"] - ph); eex[f] = float(np.hypot(F.loc[f, "err"], ph * np.hypot(F.loc[f, "sig_pred"], const_get(C, "sys", f, P["pkind"], 0.02) if f in IR else 0.02)))
    out["excess_njy"] = {f: [ex[f], eex[f]] for f in ex}
    # companion of the dwarf sequence at the white dwarf's distance
    dist = w.get("rgeo", np.nan)
    if not (np.isfinite(dist) and dist > 0): dist = 1000.0 / w["Plx"] if w["Plx"] > 0 else np.nan
    out["dist_pc"] = float(dist) if np.isfinite(dist) else None
    if np.isfinite(dist) and len(ex) >= 1:
        import importlib.util; L = open(W + "/ext/mamajek_EEM_dwarf.txt").read().split("\n"); h = [i for i, l in enumerate(L) if l.startswith("#SpT")]; cols = L[h[0]].replace("#", "").split(); best = []
        def num(x):
            try: return float(x.rstrip(":"))
            except Exception: return np.nan
        for l in L[h[0] + 1:h[1]]:
            p = l.split()
            if len(p) < len(cols) - 1 or not re.match(r"^[KMLTY]\d", p[0]): continue
            r = dict(zip(cols, p)); MJ, MK, JH, HK, MG, GRP = num(r["M_J"]), num(r["M_Ks"]), num(r["J-H"]), num(r["H-Ks"]), num(r["M_G"]), num(r["G-Rp"])
            if not (np.isfinite(MJ) and np.isfinite(MK)): continue
            MH = MJ - JH if np.isfinite(JH) else MK + HK; dm = 5 * np.log10(dist / 10); fJ, fH, fK = [float(ab2njy(M + wm.V2AB[b] + dm)) for M, b in ((MJ, "J2"), (MH, "H2"), (MK, "K2"))]
            lam = dict(J=wm.PIVOT["J2"], H=wm.PIVOT["H2"], K=wm.PIVOT["K2"], RP=wm.PIVOT["RP"]); ip = lambda l, l1, f1, l2, f2: float(np.exp(np.log(f1) + np.log(l / l1) / np.log(l2 / l1) * (np.log(f2) - np.log(f1))))
            c = dict(f129=fJ, f158=fH, f213=fK, f184=ip(PIV["f184"], lam["H"], fH, lam["K"], fK), f146=ip(PIV["f146"], lam["J"], fJ, lam["H"], fH))
            if np.isfinite(MG) and np.isfinite(GRP):
                fR = float(ab2njy(MG - GRP + wm.V2AB["RP"] + dm)); c["f087"] = ip(PIV["f087"], lam["RP"], fR, lam["J"], fJ); c["f106"] = ip(PIV["f106"], lam["RP"], fR, lam["J"], fJ); c["f062"] = float(ab2njy(MG + wm.V2AB["G"] + dm))
            fs = [f for f in ex if f in c]
            if fs: best.append((float(sum(((ex[f] - c[f]) / eex[f]) ** 2 for f in fs)), r["SpT"], len(fs), {f: round(c[f], 1) for f in fs}))
        best.sort(); out["companion_fit"] = [dict(chi2=b[0], spt=b[1], n_filters=b[2], model_njy=b[3]) for b in best[:5]]
    # blackbody added to the photosphere: temperature and solid-angle scale by chi-square over the filters with an excess measurement
    fs = [f for f in ALLF if f in ex]
    if len(fs) >= 2:
        lamg = np.geomspace(3000, 60000, 2000); bbs = []
        for Tb in np.arange(500, 4001, 100):
            m = np.array([synth_fnu(lamg, np.pi * planck_flam(lamg, Tb), f.upper()) for f in fs]); y = np.array([ex[f] for f in fs]); e = np.array([eex[f] for f in fs]); a = (m * y / e ** 2).sum() / (m * m / e ** 2).sum()
            bbs.append((float((((y - a * m) / e) ** 2).sum()), int(Tb), float(a)))
        bbs.sort(); out["blackbody_fit"] = dict(best_T=bbs[0][1], chi2=bbs[0][0], n_filters=len(fs), T_within_dchi2_1=[min(b[1] for b in bbs if b[0] < bbs[0][0] + 1), max(b[1] for b in bbs if b[0] < bbs[0][0] + 1)])
    json.dump(out, open("%s/dossier_%d.json" % (outdir, iwd), "w"), indent=1, default=str)
    # SED figure
    fig, ax = plt.subplots(figsize=(7, 4.5)); lam_ = [PIV[f] / 1e4 for f in F.index]; ax.errorbar(lam_, F.flux / 1e3, yerr=F.err / 1e3, fmt="o", color="C3", label="Roman (zero points corrected)", zorder=5)
    dl = {f: float(np.log(F.loc[f, "flux"] / F.loc[f, "pred"]) - np.log1p(F.loc[f, "frac_excess"])) for f in F.index}
    ax.plot(lam_, [F.loc[f, "pred"] * np.exp(dl[f]) / 1e3 for f in F.index], "s", mfc="none", color="k", label="photosphere prediction (on the Roman scale)")
    for b, (fv, ev) in o["gaia"].items(): ax.errorbar(wm.PIVOT[b] / 1e4, fv / 1e3, yerr=ev / 1e3, fmt="^", color="C0", label="Gaia" if b == "G" else None)
    for name, cols in (("2MASS", (("j_m", "j_msigcom", "J2"), ("h_m", "h_msigcom", "H2"), ("k_m", "k_msigcom", "K2"))), ("VHS", (("JAPERMAG3", "JAPERMAG3ERR", "JV"), ("HAPERMAG3", "HAPERMAG3ERR", "HV"), ("KSAPERMAG3", "KSAPERMAG3ERR", "KV"))), ("CatWISE2020", (("w1mpro", "w1sigmpro", "W1"), ("w2mpro", "w2sigmpro", "W2")))):
        d = arch.get(name, (None, ""))[0]
        if d is None or not len(d) or d.sep_at_epoch.iloc[0] > 2.0: continue
        r = d.iloc[0]
        for mc, ec, b in cols:
            if b in wm.V2AB and np.isfinite(r.get(mc, np.nan)) and r[mc] > 0:
                fv = float(ab2njy(r[mc] + wm.V2AB[b])); e_ = r.get(ec, np.nan); ax.errorbar(wm.PIVOT[b] / 1e4, fv / 1e3, yerr=(fv * 0.921 * e_ / 1e3) if np.isfinite(e_) else None, fmt="D", ms=4, color="C2", label=name if mc == cols[0][0] else None)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("wavelength (micron)"); ax.set_ylabel("flux density (microJy)"); ax.set_title("%s   G=%.2f   Teff used %.0f K (%s)" % (t.wd, t.G, t.T_used, t.pkind), fontsize=9); ax.legend(fontsize=7); fig.tight_layout(); fig.savefig("%s/sed_%d.png" % (outdir, iwd), dpi=120); plt.close(fig)
    return out
if __name__ == "__main__":
    iwd = int(sys.argv[1]); outdir = sys.argv[2] if len(sys.argv) > 2 else W + "/dossier"; o = dossier(iwd, outdir)
    print(json.dumps({k: o[k] for k in ("wd", "gaia", "ra", "dec", "G", "dist_pc", "roman", "excess_njy", "companion_fit", "blackbody_fit") if k in o}, indent=1, default=str)[:6000])
    for k, v in o["archival"].items(): print(k, v["status"], "rows:", None if v["rows"] is None else len(v["rows"]), "" if not v["rows"] else {kk: vv for kk, vv in v["rows"][0].items()})
    print("SIMBAD within 30 arcsec:", o["simbad_30arcsec"]["status"], o["simbad_30arcsec"]["rows"])
