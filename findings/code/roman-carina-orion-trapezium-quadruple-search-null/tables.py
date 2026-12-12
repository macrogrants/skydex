"""Table-building functions shared by 08_tables.py (Carina release image) and 15_orion_products.py (program 1083 field).

Inputs: a quartets.Cat, optional audit summary (10_audit.py) and 2MASS matches.  Outputs: none (library).  Run: not run directly.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quartets import *
import photom

cat = None; audit = {}; nir = {}; pixfun = None; bprp = None


def setup(cat_, audit_=None, nir_=None, pixfun_=None):
    """pixfun_(catalogue index) -> (x, y) pixel coordinates to quote; default: release-image pixels from the Cat."""
    global cat, audit, nir, pixfun, bprp
    cat = cat_; audit = audit_ or {}; nir = nir_ or {}; pixfun = pixfun_
    bprp = cat.df.bp_rp.values.astype(float)


def quartet_record(idx, name, extra=None, labels="ABCD", sort=True):
    """Exact measurements for one quartet (indices ordered A..D by G unless sort=False, when `labels` name them)."""
    idx = order_by_G(idx) if sort else np.asarray(idx)
    Q = np.array([idx])
    cf, T = search(cat, Q=Q, return_table=True, keep="all")
    r = T.iloc[0]
    ra = cat.df.ra.values[idx]; dec = cat.df.dec.values[idx]
    seps = sorted(float(angsep(ra[a], dec[a], ra[b], dec[b])) for a, b in PAIRS)        # exact great-circle separations
    dpc = float(r.dpc) if np.isfinite(r.dpc) else np.nan
    q = dict(name=name, tier=r.tier + ("R" if r.nrelaxed > 0 else ""), carina_consistent=bool(r.carina), distance_pc=dpc,
             distance_basis="2350 pc adopted (mean parallax %.3f +/- %.3f mas is inside the 0.35-0.50 mas Carina window)" % (r.mean_plx, r.e_mean_plx) if r.carina
             else "1/(mean parallax %.3f +/- %.3f mas)" % (r.mean_plx, r.e_mean_plx),
             d_min_arcsec=seps[0], d_max_arcsec=seps[5], d_min_AU=seps[0] * dpc, d_max_AU=seps[5] * dpc, ratio_d6_d1=seps[5] / seps[0], ratio_d2_d1=seps[1] / seps[0],
             hull="triangle + 1 interior star" if r.hull_triangle else "convex quadrilateral", procrustes_rms=float(r.procrustes), R4_arcsec=float(r.R4),
             chi2_9dof=float(r.chi2), p_chi2=float(r.p_chi2), chi2_pm_6dof=float(r.chi2pm), sigma_int_mas_yr=float(r.sig_int),
             mean_parallax=float(r.mean_plx), mean_pmra=float(r.mean_pmra), mean_pmdec=float(r.mean_pmdec),
             N_iso=int(r.N_iso), N_ann=int(r.N_ann), lam=float(r.lam), P_false=float(r.P3), P_false_Nge4=float(r.P4),
             N_iso_b=int(r.N_iso_b), N_ann_b=int(r.N_ann_b), P_false_b=float(r.P3_b), N_2p_untestable=int(r.N_2p), N_gaia_any_within_2p5R4=int(r.N_any),
             pass_K1=bool(r.pass_K1), pass_I1=bool(r.pass_I1), pass_F1=bool(r.pass_F1), pass_I1b=bool(r.pass_I1b), pass_F1b=bool(r.pass_F1b),
             all_in_image=bool(r.all_inb and not r.centroid_blank), all_s2=bool(r.all_s2))
    if extra: q.update(extra)
    stars = []
    for k, i in enumerate(idx):
        sid = int(cat.sid[i])
        J = Ks = np.nan
        n = nir.get(str(sid), {})
        J = n.get("Jmag", np.nan); Ks = n.get("Kmag", np.nan)
        m, av, how = photom.mass_estimate(cat.G[i], bprp[i], dpc, J, Ks) if np.isfinite(dpc) else (np.nan, np.nan, "none")
        a = audit.get((extra or {}).get("audit_key", name), {})
        ss = next((s for s in a.get("star_simbad", []) if int(s.get("source_id", -1)) == sid), None)
        xp, yp = pixfun(i) if pixfun else (cat.xpix[i], cat.ypix[i])
        stars.append(dict(star=labels[k], gaia_dr3_source_id=sid, ra_icrs_2016=float(ra[k]), dec_icrs_2016=float(dec[k]),
                          x_px=float(xp), y_px=float(yp),
                          parallax=float(cat.plx[i]), parallax_error=float(cat.eplx[i]), pmra=float(cat.pmra[i]), pmra_error=float(cat.epmra[i]),
                          pmdec=float(cat.pmdec[i]), pmdec_error=float(cat.epmdec[i]), parallax_over_error=float(cat.poe[i]),
                          G=float(cat.G[i]), BP_RP=float(bprp[i]), RUWE=float(cat.ruwe[i]), astrometric_params_solved=int(cat.aps[i]),
                          J_2MASS=J, Ks_2MASS=Ks, mass_Msun_approx=m, A_V_approx=av, mass_method=how,
                          simbad=("; ".join("%s [%s]" % (a_, b_) for a_, b_ in zip(ss["ids"], ss["otypes"])) if ss and ss["ids"] else ("no SIMBAD object within 3\"" if ss else "not queried"))))
    q["stars"] = stars
    q["source_ids"] = [s["gaia_dr3_source_id"] for s in stars]
    return q


def order_by_G(idx):
    idx = np.asarray(idx); return idx[np.argsort(cat.G[idx])]


def md_quartet(q, rank=None):
    L = []
    L.append("### %s%s" % (("%d. " % rank) if rank else "", q["name"]))
    if q.get("status"): L.append("**Status:** %s" % q["status"])
    L.append("")
    L.append("- Distance: %.0f pc (%s)" % (q["distance_pc"], q["distance_basis"]))
    L.append("- Separations: d_min = %.2f\" (%.0f AU), d_max = %.2f\" (%.0f AU); d6/d1 = %.2f, d2/d1 = %.2f; tier %s" % (q["d_min_arcsec"], q["d_min_AU"], q["d_max_arcsec"], q["d_max_AU"], q["ratio_d6_d1"], q["ratio_d2_d1"], q["tier"]))
    L.append("- Shape: %s; Procrustes RMS to the centred equilateral triangle = %.3f; R4 = %.2f\"" % (q["hull"], q["procrustes_rms"], q["R4_arcsec"]))
    L.append("- Kinematics: chi2 = %.1f for 9 dof (p = %.3g), proper-motion-only chi2 = %.1f for 6 dof; floor %.3f mas/yr; mean (plx, pmra, pmdec) = (%.3f, %.3f, %.3f)" % (q["chi2_9dof"], q["p_chi2"], q["chi2_pm_6dof"], q["sigma_int_mas_yr"], q["mean_parallax"], q["mean_pmra"], q["mean_pmdec"]))
    L.append("- Isolation (strict, all 5/6-parameter neighbours): %d co-moving within 2.5 R4; annulus count %d -> lambda = %.3f, P_false = P(N>=3) = %.2g (P(N>=4) = %.2g)" % (q["N_iso"], q["N_ann"], q["lam"], q["P_false"], q["P_false_Nge4"]))
    L.append("- Isolation (variant B, quality-matched neighbours only): %d within 2.5 R4; annulus %d; P_false = %.2g. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: %d (of %d Gaia sources of any kind)" % (q["N_iso_b"], q["N_ann_b"], q["P_false_b"], q["N_2p_untestable"], q["N_gaia_any_within_2p5R4"]))
    if q.get("fails"): L.append("- **Fails:** %s" % q["fails"])
    if q.get("novelty"): L.append("- Novelty audit: %s" % q["novelty"])
    if q.get("pixels"): L.append("- Roman pixels: %s" % q["pixels"])
    L.append("")
    L.append("| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in q["stars"]:
        L.append("| %s | %d | %.7f | %.7f | %.1f | %.1f | %.3f +/- %.3f | %.3f +/- %.3f | %.3f +/- %.3f | %.1f | %.2f | %.2f | %.2f%s | %s | %s | %s |" % (
            s["star"], s["gaia_dr3_source_id"], s["ra_icrs_2016"], s["dec_icrs_2016"], s["x_px"], s["y_px"], s["parallax"], s["parallax_error"], s["pmra"], s["pmra_error"],
            s["pmdec"], s["pmdec_error"], s["parallax_over_error"], s["G"], s["BP_RP"], s["RUWE"], " (!)" if s["RUWE"] >= 1.4 else "",
            ((">%.1f (B9V or earlier)" % s["mass_Msun_approx"]) if s["mass_method"].startswith("lower limit") else ("%.1f (%s)" % (s["mass_Msun_approx"], s["mass_method"]))) if np.isfinite(s["mass_Msun_approx"]) else "n/a",
            ("%.1f" % s["A_V_approx"]) if np.isfinite(s["A_V_approx"]) else "n/a", s["simbad"]))
    L.append("")
    return "\n".join(L)


def flat(qs):
    rows = []
    for rank, q in enumerate(qs, 1):
        base = {k: v for k, v in q.items() if k not in ("stars", "source_ids")}
        for s in q["stars"]:
            rows.append(dict(rank=rank, **base, **s))
    return pd.DataFrame(rows)


