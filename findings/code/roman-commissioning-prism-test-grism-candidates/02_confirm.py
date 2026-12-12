import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code/muse_prism"); import speclib as L
# Confirmation scoring for the 18 (RULES P3). Reads PRISM stacks in work/muse_prism/spec/stack/,
# the P1 hiermodel LOO MADs (hiermodel_summary.csv written by 46b copy) and the wave-1 table.
F = pd.read_csv("work/muse_prism/candidates18_wave1.csv").set_index("cid")
H = pd.read_csv("work/muse_prism/spec/hiermodel_summary.csv")
usable = H[(H.element == "PRISM") & (H.usable)]
mad_t = usable.set_index([usable.program, usable.detector]).t_loo_mad.to_dict()
def tol_nm(lam, cid):
    z = np.load("work/muse_prism/spec/stack/PRISM_%s.npz" % cid, allow_pickle=False)
    exps = [str(e) for e in z["exposures"]]
    mads = []
    for e in exps:
        prog = int(e[1:6]); det = int(e.split("_wfi")[1][:2])
        if (prog, det) in mad_t: mads.append(mad_t[(prog, det)])
    mad = max(mads) if mads else 8.0
    sig = float(z["sig_px"])
    lam_t, D, P = L.prism_table()
    d = float(np.interp(lam, lam_t, D))
    return d * np.sqrt(mad ** 2 + (2 * sig) ** 2), mad, sig, exps
rows = []
for cid, r in F.iterrows():
    lam_g = float(r.lam_nm); Fg = float(r.line_flux_1e17) * 1e-17
    base = dict(cid=cid, ra=float(r.ra), dec=float(r.dec), lam_grism=lam_g, flux_grism_1e17=float(r.line_flux_1e17))
    try:
        z = np.load("work/muse_prism/spec/stack/PRISM_%s.npz" % cid, allow_pickle=False)
    except Exception:
        rows.append({**base, "verdict": "INDETERMINATE", "reason": "no prism stack (no coverage of usable dets)", "n_frames": 0})
        continue
    lam = z["lam"]; flux = z["flux"]; sig = z["sigma"]; cmag = z["cmag"]
    tol, mad, sigpx, exps = tol_nm(lam_g, cid)
    sn = np.where(sig > 0, flux / sig, np.nan)
    win = (np.abs(lam - lam_g) <= tol) & np.isfinite(sn)
    if win.sum() == 0:
        rows.append({**base, "verdict": "INDETERMINATE", "reason": "expected wavelength outside prism stack range", "n_frames": int(z["n_frames"]), "tol_nm": tol, "mad_t_px": mad})
        continue
    j = np.where(win)[0][np.nanargmax(sn[win])]
    j_at = int(np.argmin(np.abs(lam - lam_g)))
    sig_exp = float(sig[j_at]) if np.isfinite(sig[j_at]) else float(np.nanmedian(sig[win]))
    Fp = float(flux[j] * 1e17); SNp = float(sn[j]); cm = float(cmag[j])
    # fnu ratio median 1050-1850 from stack fnu vs catalogue SED (objects file)
    O = pd.read_csv("work/muse_prism/objects_candidates18.csv").set_index("cid")
    o = O.loc[cid]; cat = L.fnu_njy(dict(m_f106=o.m_f106, m_f129=o.m_f129, m_f158=o.m_f158, m_f184=o.m_f184), lam)
    kk = (lam >= 1050) & (lam <= 1850) & np.isfinite(z["fnu"]) & (cat > 0)
    fnu_r = float(np.nanmedian((z["fnu"] / cat)[kk])) if kk.sum() > 10 else np.nan
    h1 = float(np.nanmax(np.where((np.abs(lam - lam[j]) <= tol) & np.isfinite(z["h1"] / np.where(z["h1_sigma"] > 0, z["h1_sigma"], np.nan) if "h1" in z.files else np.nan), z["h1"] / np.where(z["h1_sigma"] > 0, z["h1_sigma"], np.inf), np.nan))) if "h1" in z.files else np.nan
    exp_sn = Fg / sig_exp if sig_exp > 0 else np.nan
    rows.append({**base, "verdict": "", "n_frames": int(z["n_frames"]), "tol_nm": round(tol, 1), "mad_t_px": mad, "sig_px": sigpx,
                 "lam_peak_prism": float(lam[j]), "flux_prism_1e17": Fp, "sn_peak": SNp, "flux_at_1e17": float(flux[j_at] * 1e17),
                 "sigma_exp_1e17": sig_exp * 1e17, "expected_sn": exp_sn, "ratio_p_g": Fp / float(r.line_flux_1e17),
                 "cmag_at_peak": cm, "fnu_ratio_med": fnu_r, "h1_sn_nearpeak": h1,
                 "exposures": ";".join(exps), "starts": ";".join(str(s) for s in z["starts"]) if "starts" in z.files else ""})
R = pd.DataFrame(rows)
def verdict(r):
    if not r.get("verdict", ""):
        if not np.isfinite(r.get("sn_peak", np.nan)): return "INDETERMINATE", r.get("reason", "no peak")
        if (np.isfinite(r.get("cmag_at_peak", 99)) and r.get("cmag_at_peak") <= 21.0) or (np.isfinite(r.get("fnu_ratio_med", np.nan)) and not (0.6 <= r.get("fnu_ratio_med") <= 1.7)):
            return "CONTAMINATED", "cmag<=21 or fnu ratio outside [0.6,1.7] at expected wavelength"
        if r.get("sn_peak", 0) >= 5.0:
            return "CONFIRMED", ("flux ratio discrepant" if not (0.25 <= r.get("ratio_p_g", np.nan) <= 4) else "line at expected wavelength >=5 sigma")
        if np.isfinite(r.get("expected_sn", np.nan)) and r.get("expected_sn") >= 6.0 and r.get("sn_peak", 99) < 3.0 and (r.get("flux_at_1e17") + 3 * r.get("sigma_exp_1e17")) < 0.5 * r.get("flux_grism_1e17"):
            return "REFUTED", "expected_sn>=6 but prism peak <3 sigma and +3sigma limit <0.5 grism flux"
        return "INDETERMINATE", "marginal or prism sensitivity insufficient (expected_sn=%.2f)" % r.get("expected_sn", np.nan)
    return r.get("verdict", ""), r.get("reason", "")
vv = [verdict(r) for r in R.to_dict("records")]
R["verdict"] = [v[0] for v in vv]; R["reason"] = [v[1] for v in vv]
R.to_csv("work/muse_prism/confirmation18.csv", index=False)
print(R[["cid", "lam_grism", "flux_grism_1e17", "n_frames", "lam_peak_prism", "flux_prism_1e17", "sn_peak", "sigma_exp_1e17", "expected_sn", "cmag_at_peak", "fnu_ratio_med", "verdict"]].to_string(index=False))
print(R.verdict.value_counts().to_dict())
