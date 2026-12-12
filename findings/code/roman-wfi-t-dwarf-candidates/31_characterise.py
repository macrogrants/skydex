"""Final table of candidates: stage-B result, visual verdict, proper motion, Euclid photometry and the joint SED fit, type,
distance, tangential velocity, and the novelty checks.
usage: 31_characterise.py <tag> positions      -> work/ucd/final/positions_<tag>.csv (stage-B survivors not rejected by eye; input of 32_novelty.py)
       31_characterise.py <tag> final          -> work/ucd/final/candidates_<tag>.csv, candidates_<tag>.txt, sed_<tag>.png
Visual verdicts are read from work/ucd/visual_<tag>.csv (name, verdict, note), written by hand after looking at every sheet.
Euclid fluxes (Y, J, H; microJy x 1000 -> nJy): DR1 deep-survey MER catalogue where it has a source within 0.6 arcsec, else Q1.
(DR1 wide survey where the deep survey has no source: same treatment, error = catalogued error x 2.5 (template fit) or x 1.7 (aperture).)
DR1: the template-fit flux where it exists, else the 2-FWHM aperture flux; both are brought to the Roman scale with the offsets
measured on stars by 33_euclid_scale.py, and the error is the larger of the catalogued error and the scatter measured there
for faint stars (the catalogued template-fit errors are 2 to 3 times too small), with a 10 per cent floor. Q1: template-fit
flux, offsets of synth/euclid_vs_roman_scale_check.csv, catalogued error x 2.5, 10 per cent floor. VIS is not fitted (the SpeX
templates do not cover it); its signal-to-noise is listed. Roman has a 5 per cent floor. Magnitudes listed for the Euclid
bands are on the Roman scale (offset applied)."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import glob, json, sedfit
tag, mode = sys.argv[1:3]; O = W + "/final"; os.makedirs(O, exist_ok=True)
vis = pd.read_csv(W + "/visual_%s.csv" % tag) if os.path.exists(W + "/visual_%s.csv" % tag) else pd.DataFrame(dict(name=[], verdict=[], note=[]))
rows = []
for f in sorted(glob.glob(W + "/*/stageB_%s.csv" % tag)):
    field = f.split("/")[-2]; S = pd.read_csv(f); A = pd.read_csv(W + "/%s/stageA_candidates.csv" % field)
    S = S.merge(A[["name", "ra", "dec", "rid", "mjd", "nexp", "ext_f129"]], on="name", how="left"); S["field"] = field; rows.append(S)
S = pd.concat(rows, ignore_index=True).merge(vis, on="name", how="left")
S["final"] = S.pass_B & ~(S.verdict.astype(str).str.startswith("reject"))
# rule B8 (amendment 6): latent-image test, 37_latent.py. In mode "positions" (list for the catalogue checks) it is not
# applied, so that the checks can run while the test is still running; in mode "final" a candidate is kept only if the
# test was run for its field and its clean detections satisfy rule B2 by themselves.
lat = {}
for f in sorted(glob.glob(W + "/*/latent_%s_summary.csv" % tag)):
    q = pd.read_csv(f)
    for r in q.itertuples(): lat[(f.split("/")[-2], r.name)] = (bool(r.B2_from_clean_detections), int(r.n_pairs_flagged), int(r.n_pairs_not_checkable), str(r.flagged_pairs) if str(r.flagged_pairs) != "nan" else "")
S["latent"] = ["" if not fin else ("not run" if (fl, n) not in lat else ("pass" if lat[(fl, n)][0] else "fail")) for fin, fl, n in zip(S.final, S.field, S.name)]
S["latent_flagged_pairs"] = [lat.get((fl, n), (0, 0, 0, ""))[1] for fl, n in zip(S.field, S.name)]; S["latent_uncheckable_pairs"] = [lat.get((fl, n), (0, 0, 0, ""))[2] for fl, n in zip(S.field, S.name)]
S["latent_detail"] = [lat.get((fl, n), (0, 0, 0, ""))[3] for fl, n in zip(S.field, S.name)]
if mode != "positions":
    S[S.final & (S.latent != "pass")][["name", "field", "ra", "dec", "sn_f129", "type_best", "latent", "latent_flagged_pairs", "latent_uncheckable_pairs", "latent_detail"]].to_csv(O + "/latent_rejected_%s.csv" % tag, index=False)
    print("latent test: pass %d, fail %d, not run %d" % (int((S.latent == "pass").sum()), int((S.latent == "fail").sum()), int((S.latent == "not run").sum())))
    S["final"] = S.final & (S.latent == "pass")
# the same object selected in two overlapping fields: the row with the higher forced S/N(F129) is the primary one
S["dup_of_field"] = ""
o = S[S.final].sort_values("sn_f129", ascending=False).index.tolist(); seen = []
for i in o:
    for j in seen:
        if S.field[i] != S.field[j] and sep_arcsec(S.ra[i], S.dec[i], S.ra[j], S.dec[j]) < 1.0: S.loc[i, "dup_of_field"] = S.field[j]; break
    else: seen.append(i)
if mode == "positions":
    S[S.final & (S.dup_of_field == "")][["name", "ra", "dec", "field"]].to_csv(O + "/positions_%s.csv" % tag, index=False)
    print("stage-B survivors:", int(S.pass_B.sum()), " kept after the visual check:", int(S.final.sum())); print(S[S.final][["name", "field", "ra", "dec", "type_best", "sn_f129"]].to_string()); sys.exit()
Fn = S[S.final].reset_index(drop=True)
pm = pd.read_csv(W + "/pm/pm_%s.csv" % tag) if os.path.exists(W + "/pm/pm_%s.csv" % tag) else pd.DataFrame(dict(name=[]))
nov = pd.read_csv(O + "/novelty_%s.csv" % tag) if os.path.exists(O + "/novelty_%s.csv" % tag) else pd.DataFrame(dict(name=[]))
e1 = pd.read_csv(O + "/novelty_%s_euclid_dr1_deep.csv" % tag) if os.path.exists(O + "/novelty_%s_euclid_dr1_deep.csv" % tag) else None
eq = pd.read_csv(O + "/novelty_%s_euclid_q1.csv" % tag) if os.path.exists(O + "/novelty_%s_euclid_q1.csv" % tag) else None
e2w = pd.read_csv(O + "/novelty_%s_euclid_dr1_wide.csv" % tag) if os.path.exists(O + "/novelty_%s_euclid_dr1_wide.csv" % tag) else None
AB = pd.read_csv(W + "/synth/absmag_by_type.csv").set_index("sptn"); T = sedfit.templates()
RF = [f for f in RFILT if "f_" + f in Fn]; EB = [("euclid_vis", "flux_vis_psf", "fluxerr_vis_psf"), ("euclid_y", "flux_y_templfit", "fluxerr_y_templfit"), ("euclid_j", "flux_j_templfit", "fluxerr_j_templfit"), ("euclid_h", "flux_h_templfit", "fluxerr_h_templfit")]
SC = pd.read_csv(W + "/synth/euclid_dr1_aper_scale.csv").set_index(["band", "kind"]); NZ = pd.read_csv(W + "/synth/euclid_dr1_aper_noise.csv")
NZ = NZ[NZ.m_lo >= 23].groupby(["band", "kind"]).sigma_resid_uJy.median()            # empirical 1-sigma of faint stars, microJy (Roman scale)
EOFFQ = {"y": 0.035, "j": 0.103, "h": 0.117}                                         # Q1 template-fit: observed minus synthetic, mag (brighter than Roman)


def euclid_fluxes(lab, q):
    """[(band name, flux nJy, error nJy, kind)] on the Roman scale"""
    o = []
    for b in ("y", "j", "h"):
        if lab in ("DR1 deep", "DR1 wide"):
            for kind in ("templfit", "2fwhm_aper"):
                f = q.get("flux_%s_%s" % (b, kind), np.nan); e = q.get("fluxerr_%s_%s" % (b, kind), np.nan)
                if np.isfinite(f) and np.isfinite(e) and e > 0:
                    zc = 10 ** (0.4 * SC.loc[(b, kind), "offset_mag"]); f = f * zc
                    e = max(e * zc, float(NZ.loc[(b, kind)])) if lab == "DR1 deep" else e * zc * (2.5 if kind == "templfit" else 1.7)       # wide survey: catalogued error x the under-estimate measured in the deep field
                    o.append(("euclid_" + b, 1e3 * f, 1e3 * float(np.hypot(e, 0.10 * max(f, 0))), kind)); break
        else:
            f = q.get("flux_%s_templfit" % b, np.nan); e = q.get("fluxerr_%s_templfit" % b, np.nan)
            if np.isfinite(f) and np.isfinite(e) and e > 0:
                zc = 10 ** (0.4 * -EOFFQ[b]); f = f * zc; e = 2.5 * e * zc; o.append(("euclid_" + b, 1e3 * f, 1e3 * float(np.hypot(e, 0.10 * max(f, 0))), "templfit"))
    return o


out = []; seds = []
for _, c in Fn.iterrows():
    rec = dict(name=c["name"], field=c.field, dup_of_field=c.dup_of_field, latent_flagged_pairs=c.latent_flagged_pairs, latent_uncheckable_pairs=c.latent_uncheckable_pairs, ra=round(c.ra, 6), dec=round(c.dec, 6), mjd=round(c.mjd, 2), morph=c.morph, conc=c.conc, conc_err=c.conc_err, note=c.get("note"))
    fl = np.array([c.get("f_" + f, np.nan) for f in RF]); er = np.array([c.get("e_" + f, np.nan) for f in RF])
    for f, a, b in zip(RF, fl, er):
        rec["m_" + f] = round(abmag(a), 2) if a > 2 * b else np.nan; rec["sn_" + f] = round(a / b, 1) if b > 0 else np.nan
        rec["lim2_" + f] = round(abmag(max(a, 0) + 2 * b), 2) if np.isfinite(b) else np.nan
    best, chi2, nb = sedfit.fit(RF, fl, er, floor=0.05); oth = {k: v[0] for k, v in best.items() if k != "TY"}; hb = min(oth, key=oth.get)
    tr = sedfit.type_range(np.where(T.cls.values == "TY", chi2, np.inf))
    rec.update(roman_nband=nb, roman_chi2_TY=round(best["TY"][0], 1), roman_best_TY=T.label.values[best["TY"][1]], roman_hardest=hb, roman_best_contaminant=str(T.name.values[best[hb][1]])[:40], roman_dchi2=round(oth[hb] - best["TY"][0], 1),
               **{"roman_dchi2_" + k: round(v - best["TY"][0], 1) for k, v in oth.items()})
    rec.update(spt_lo=tr["spt_lo"], spt_hi=tr["spt_hi"], teff_lo=tr["teff_lo"], teff_hi=tr["teff_hi"])
    # proper motion
    p = pm[pm.name == c["name"]]
    if len(p) and np.isfinite(p.iloc[0].get("pm", np.nan)):
        p = p.iloc[0]; rec.update(pmra=round(p.pmra, 1), pmdec=round(p.pmdec, 1), pm=round(p.pm, 1), pm_err_axis=round(p.pm_err_axis, 1), pm_S=round(p.S, 2), pm_p_null=p.get("p_null", np.nan), euclid_q1_sep=p.euclid_sep, euclid_vis_det=p.vis_det, dt_yr=round(p.dt_yr, 3))
    elif len(p): rec["pm_note"] = str(p.iloc[0].get("euclid"))
    # Euclid photometry
    src = None
    for lab, e in (("DR1 deep", e1), ("DR1 wide", e2w), ("Q1", eq)):
        if e is None: continue
        q = e[(np.abs(e.q_ra - c.ra) < 1e-6) & (np.abs(e.q_dec - c.dec) < 1e-6)]
        if len(q):
            s = sep_arcsec(q.ra.values, q.dec.values, c.ra, c.dec); i = int(np.argmin(s))
            if s[i] < 0.6: src = (lab, q.iloc[i], float(s[i])); break
    filts = list(RF); f2 = list(fl); e2 = list(er)
    if src is not None:
        lab, q, s = src; rec.update(euclid_release=lab, euclid_object_id=int(q.object_id), euclid_sep=round(s, 2))
        for tn, a, b, kind in euclid_fluxes(lab, q):
            filts.append(tn); f2.append(a); e2.append(b); rec["m_" + tn] = round(abmag(a), 2) if a > 2 * b else np.nan; rec["sn_" + tn] = round(a / b, 1); rec["lim2_" + tn] = round(abmag(max(a, 0) + 2 * b), 2); rec["kind_" + tn] = kind
        if np.isfinite(q.get("flux_vis_psf", np.nan)) and q.get("fluxerr_vis_psf", 0) > 0: rec["sn_euclid_vis"] = round(q["flux_vis_psf"] / q["fluxerr_vis_psf"], 1); rec["m_euclid_vis"] = round(abmag(1e3 * q["flux_vis_psf"]), 2) if q["flux_vis_psf"] > 0 else np.nan
        rec["euclid_vis_det"] = q.get("vis_det", np.nan)
        b2, chi2b, nb2 = sedfit.fit(filts, np.array(f2), np.array(e2), floor=0.05); o2 = {k: v[0] for k, v in b2.items() if k != "TY"}; h2 = min(o2, key=o2.get)
        ie = [k for k, f in enumerate(filts) if f.startswith("euclid_")]
        if ie:
            i0 = best["TY"][1]; mg = T.loc[i0, filts].values.astype(float); mod = np.where(np.isfinite(mg), 10 ** (-0.4 * (mg - np.nanmin(mg[np.isfinite(mg)]))), np.nan)
            ir = [k for k, f in enumerate(filts) if not f.startswith("euclid_") and np.isfinite(mod[k]) and np.isfinite(f2[k])]
            a0 = np.sum(mod[ir] * np.array(f2)[ir] / np.array(e2)[ir] ** 2) / np.sum(mod[ir] ** 2 / np.array(e2)[ir] ** 2)
            z = [(f2[k] - a0 * mod[k]) / e2[k] for k in ie if np.isfinite(mod[k])]
            rec.update(euclid_pred_chi2=round(float(np.sum(np.square(z))), 1), euclid_pred_nband=len(z), euclid_sn_max=round(max(f2[k] / e2[k] for k in ie), 1),
                       euclid_sn_comb=round(float(np.sum([f2[k] / e2[k] ** 2 for k in ie]) / np.sqrt(np.sum([1 / e2[k] ** 2 for k in ie]))), 1))
        tr2 = sedfit.type_range(np.where(T.cls.values == "TY", chi2b, np.inf))
        rec.update(joint_nband=nb2, joint_chi2_TY=round(b2["TY"][0], 1), joint_best_TY=T.label.values[b2["TY"][1]], joint_hardest=h2, joint_best_contaminant=str(T.name.values[b2[h2][1]])[:40], joint_dchi2=round(o2[h2] - b2["TY"][0], 1),
                   joint_spt_lo=tr2["spt_lo"], joint_spt_hi=tr2["spt_hi"], **{"joint_dchi2_" + k: round(v - b2["TY"][0], 1) for k, v in o2.items()})
        best, chi2 = b2, chi2b; tr = tr2
    else: rec["euclid_release"] = "no Euclid source within 0.6 arcsec"
    seds.append((c["name"], filts, np.array(f2), np.array(e2), best))
    # distance from M_F129 over the allowed type range (+- the scatter of the relation), and tangential velocity
    m129 = abmag(c.f_f129); lo = tr["spt_lo"]; hi = tr["spt_hi"]
    ks = [k for k in AB.index if np.isfinite(lo) and np.floor(lo) <= k <= np.floor(hi) and np.isfinite(AB.loc[k, "M_F129"])]
    if ks:
        d = lambda M: 10 ** ((m129 - M + 5) / 5)
        kb = np.floor(tr["best_sptn"]) if np.isfinite(tr["best_sptn"]) and np.floor(tr["best_sptn"]) in ks else ks[len(ks) // 2]
        rec.update(type_best=tr["best"], d_pc=round(d(AB.loc[kb, "M_F129"])), d_lo=round(min(d(AB.loc[k, "M_F129"] + AB.loc[k, "M_F129_sd"]) for k in ks)), d_hi=round(max(d(AB.loc[k, "M_F129"] - AB.loc[k, "M_F129_sd"]) for k in ks)))
        if np.isfinite(rec.get("pm", np.nan)):
            rec.update(vtan=round(4.74e-3 * rec["pm"] * rec["d_pc"]), vtan_lo=round(4.74e-3 * max(rec["pm"] - 1.5 * rec["pm_err_axis"], 0) * rec["d_lo"]), vtan_hi=round(4.74e-3 * (rec["pm"] + 1.5 * rec["pm_err_axis"]) * rec["d_hi"]))
    else: rec["type_best"] = tr["best"]
    n = nov[nov.name == c["name"]]
    if len(n):
        for k in n.columns[1:]: rec["known_" + k] = n.iloc[0][k]
    out.append(rec)
X = pd.DataFrame(out); X.to_csv(O + "/candidates_%s.csv" % tag, index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_columns", 200); pd.set_option("display.max_colwidth", 50)
open(O + "/candidates_%s.txt" % tag, "w").write(X.T.to_string() + "\n"); print(X.T.to_string())
# SED figure
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from synlib import load_filters
seds = sorted(seds, key=lambda t: -t[2][t[1].index("f129")])[:48]            # the 48 brightest in F129
FL = load_filters(); n = len(seds); nc = min(n, 4); nr = int(np.ceil(n / max(nc, 1)))
if n:
    fig, axs = plt.subplots(nr, nc, figsize=(3.6 * nc, 2.9 * nr), squeeze=False)
    for ax, (name, filts, f2, e2, best) in zip(axs.ravel(), seds):
        lam = np.array([np.average(FL[f][0], weights=FL[f][1]) for f in filts]) / 1e4; isr = np.array([f.startswith("f") for f in filts])
        for cls, col in (("TY", "tab:blue"), (min({k: v[0] for k, v in best.items() if k != "TY"}, key=lambda k: best[k][0]), "tab:red")):
            chi, i, a = best[cls]; mg = T.loc[i, filts].values.astype(float); mod = np.where(np.isfinite(mg), 10 ** (-0.4 * (mg - np.nanmin(mg[np.isfinite(mg)]))), 0.0)
            sc = np.sum(mod * f2 / e2 ** 2) / np.sum(mod ** 2 / e2 ** 2); o = np.argsort(lam)
            ax.plot(lam[o], (sc * mod)[o], "-", color=col, lw=1, marker="_", ms=9, label="%s %s (chi2 %.1f)" % (cls, T.label.values[i][:22], chi))
        ax.errorbar(lam[isr], f2[isr], e2[isr], fmt="o", color="k", ms=4, label="Roman");
        if (~isr).any(): ax.errorbar(lam[~isr], f2[~isr], e2[~isr], fmt="s", color="gray", ms=4, mfc="none", label="Euclid")
        ax.axhline(0, color="k", lw=0.3); ax.set_title(name, fontsize=8); ax.legend(fontsize=5.5); ax.set_xlabel("wavelength (micron)", fontsize=7); ax.set_ylabel("flux (nJy)", fontsize=7); ax.tick_params(labelsize=6)
    for ax in axs.ravel()[n:]: ax.axis("off")
    fig.tight_layout(); fig.savefig(O + "/sed_%s.png" % tag, dpi=110)
