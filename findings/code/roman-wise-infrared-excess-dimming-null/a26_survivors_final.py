"""Channel A: final table of the 24 survivors of the pre-written rule, with the post-hoc second-look results
(amendments A12, A13) and a status. Nothing here changes the pre-registered verdicts; the status column is post-hoc.
Columns added: P1-P3 (a20), uncatalogued pixel peaks (a21), growth ratio and its percentile among field point sources
(a24), Gaia blend indicators (a23), W3-W1 centroid offset with the fraction of S/N-matched non-excess control stars
(offset control, 400 stars) that have an offset at least as large, the implied separation of the W3 source if the
excess comes from a second object (offset / (1 - 1/R3)), a direction test for the nearest possible contaminant, and
visual notes from the contact sheets (survivors_sheet_raw.png / _resid.png).
Output: survivors_final.csv"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import *
S = pd.read_csv(OUT + "/survivors.csv", dtype={"id": str}); Nn = pd.read_csv(OUT + "/survivors_notes.csv", dtype={"id": str}); Pk = pd.read_csv(OUT + "/survivors_pixel_peaks.csv", dtype={"id": str}); Gr = pd.read_csv(OUT + "/survivors_growth.csv", dtype={"id": str})
Gb = pd.read_csv(OUT + "/survivors_gaia_blend.csv", dtype={"source_id": str}).rename(columns={"source_id": "id"}); W = pd.read_csv(OUT + "/wise_image_checks.csv", dtype={"id": str}); C = pd.read_csv(OUT + "/wise_image_checks_offset_control.csv", dtype={"id": str}).merge(pd.read_csv(OUT + "/offset_control_cand.csv", dtype={"id": str})[["id", "w3snr"]], on="id")
Rf = pd.read_csv(OUT + "/growth_reference.csv"); Rf = Rf[(Rf.filt == "f146") & (Rf.g > 0.9) & (Rf.g < 1.6)]; X = pd.read_csv(OUT + "/excess_main.csv", dtype={"source_id": str}).set_index("source_id")
VIS = {"2103830253240315008": "clean", "2099179495152800384": "clean", "2087153895962171904": "clean; point source 2.9 arcsec", "2080403822281931008": "faint compact blob 3.0 arcsec (one exposure)", "2102613132527819776": "diffuse extended object 2-4 arcsec west-south-west, both exposures",
       "2126883511681523968": "clean; faint point source 2.7 arcsec", "2130951326746939520": "fuzzy extended object 1.5-3 arcsec west, both exposures", "2127213055931351424": "point source 1.7 arcsec (not in catalogue)", "2100135108195859328": "star superposed on an elongated galaxy",
       "2132926599383791872": "clean", "2143735211000727040": "clean", "4674604888428477568": "clean", "2128578889892819584": "clean", "2129727501584722816": "double core 1.1 arcsec; broad streak to one side", "1337956808914782848": "point source 2.5 arcsec (catalogued SDSS QSO)",
       "2104033426671297920": "nearly clean; slight asymmetry in the core residual", "2104787107531815936": "edge-on galaxy through the star position", "2127862386266745728": "fuzzy companion about 1 arcsec", "2116959491525646848": "slightly extended or double core", "2106982278197451008": "clean by eye",
       "6857403612962640640": "star inside an extended galaxy", "2143785440640390400": "point source 2.2 arcsec", "2132655359312482432": "fuzzy envelope around the star", "2107099410547338624": "two sources at 2.0 and 3.4 arcsec, one elongated"}
rows = []
for s in S.itertuples():
    x = X.loc[s.id]; w = W[W.id == s.id].iloc[0]; n = Nn[Nn.id == s.id].iloc[0]; g = Gr[Gr.id == s.id].iloc[0]; gb = Gb[Gb.id == s.id].iloc[0]; pk = Pk[(Pk.id == s.id) & ~Pk.in_catalogue & (Pk.sep <= 6)].sort_values("sep")
    dE = (w.w3_ra - w.w1_ra) * np.cos(np.radians(x.dec)) * 3600; dN = (w.w3_dec - w.w1_dec) * 3600; off = float(np.hypot(dE, dN)); c = C[(C.w3snr > x.w3snr / 1.4) & (C.w3snr < x.w3snr * 1.4)]; frac = float((c.w3_off_w1 >= off).mean()) if len(c) >= 15 else np.nan
    o = dict(id=s.id, ra=x.ra, dec=x.dec, G=x.phot_g_mean_mag, bp_rp=x.bp_rp, MG=x.MG, giant=int(x.giant), dist_pc=1000 / x.parallax, cls=x.cls, w3snr=x.w3snr, w4snr=x.w4snr, R3=x.R3, S3=x.S3, R4=x.R4, S4=x.S4, T_bb=getattr(s, "T_bb", np.nan), T_lo=getattr(s, "T_lo", np.nan), T_hi=getattr(s, "T_hi", np.nan), f_IR=getattr(s, "f_IR", np.nan), f_lo=getattr(s, "f_lo", np.nan), f_hi=getattr(s, "f_hi", np.nan), f_IR_T300=getattr(s, "f_IR_T300", np.nan),
             w3_off=off, w3_off_pa=float(np.degrees(np.arctan2(dE, dN)) % 360), n_ctrl=len(c), ctrl_frac_ge=frac, implied_sep=off / (1 - 1 / x.R3) if x.R3 > 1 else np.nan, P1=bool(n.P1), P2=bool(n.P2), P3=bool(n.P3), allwise_gaia_sep=n.allwise_gaia_sep, d12=n.d12,
             n_pix_peaks=len(pk), pix_peak_sep=float(pk.sep.iloc[0]) if len(pk) else np.nan, pix_peak_pa=float(pk.pa.iloc[0]) if len(pk) else np.nan, pix_peak_ab=float(pk.ab08.min()) if len(pk) else np.nan, pix_peak_repeats=bool((pk.repeats > 0).any()) if len(pk) else False,
             growth=g.g_min, growth_field_pct=float((Rf.g < g.g_min).mean() * 100) if np.isfinite(g.g_min) else np.nan, bp_rp_excess=gb.phot_bp_rp_excess_factor, ruwe=gb.ruwe, non_single_star=int(gb.non_single_star), gaia_var=gb.phot_variable_flag, simbad=s.simbad, otype=s.otype, visual=VIS.get(s.id, ""))
    # nearest possible contaminant: uncatalogued pixel peak, else P3 point source; predicted centroid shift if it supplied the whole excess
    cs, cp = (o["pix_peak_sep"], o["pix_peak_pa"]) if len(pk) else ((n.p3_sep, n.p3_pa) if n.P3 else (np.nan, np.nan))
    if np.isfinite(cs):
        k = (1 - 1 / x.R3) * cs; pE, pN = k * np.sin(np.radians(cp)), k * np.cos(np.radians(cp)); o.update(contam_sep=cs, contam_pa=cp, pred_shift=k, shift_mismatch=float(np.hypot(pE - dE, pN - dN)))
    ext = (len(pk) > 0 and (o["pix_peak_repeats"] or pk.n_stamps.max() == 1) and pk.snr.max() >= 7) or (np.isfinite(g.g_min) and o["growth_field_pct"] >= 84) or any(k in o["visual"] for k in ("galaxy", "fuzzy", "diffuse", "double", "elongated"))
    agn = o["P1"] or (o["P2"] and not o["giant"] and (o["P3"] or len(pk) > 0)) or (np.isfinite(o.get("shift_mismatch", np.nan)) and o["shift_mismatch"] < 0.6 and o.get("pred_shift", 0) > 0.6)
    disp = np.isfinite(frac) and frac == 0 and off > 1.2
    o["status"] = "contaminant resolved in Roman pixels" if ext else ("WISE source displaced toward a Roman source or AGN-like" if agn else ("not refuted; W3 centroid displaced beyond all matched controls" if disp else "not refuted")); rows.append(o)
R = pd.DataFrame(rows).sort_values("G"); R.to_csv(OUT + "/survivors_final.csv", index=False); pd.set_option("display.width", 330); pd.set_option("display.max_colwidth", 60)
print(R[["id", "G", "cls", "w3snr", "R3", "w3_off", "ctrl_frac_ge", "implied_sep", "P1", "P2", "P3", "n_pix_peaks", "pix_peak_sep", "growth", "growth_field_pct", "bp_rp_excess", "contam_sep", "pred_shift", "shift_mismatch", "status"]].round(2).to_string(index=False)); print(R.status.value_counts().to_string())
