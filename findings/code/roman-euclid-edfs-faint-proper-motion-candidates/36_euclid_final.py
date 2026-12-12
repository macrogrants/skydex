"""Field B final table: joins the search result with every later test (band variants, NISP same-band motion, DECam
catalogue and pixel epochs, VISTA VHS, Gaia position, Roman-only motion, known-object checks) for the 15 stars without a
Gaia motion that reached S >= 5, applies the pass/fail rules of amendments A8c and A10-A10c, and writes the products.
usage: 36_euclid_final.py <name>
Output: work/pm/<name>/products/edfs_candidates.csv, edfs_epochs.csv, final_summary.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
name = sys.argv[1]; O = W + "/" + name; PR = O + "/products"; os.makedirs(PR, exist_ok=True)
T0 = pd.read_parquet(O + "/pm_all.parquet").drop_duplicates("fid").set_index("fid"); C = pd.read_csv(O + "/candidates.csv")
EU = pd.read_parquet(W + "/ext/euclid_q1_%s.parquet" % name, columns=["object_id", "flux_y_templfit", "flux_j_templfit", "flux_h_templfit", "flux_vis_psf"]).drop_duplicates("object_id").set_index("object_id")
EP = pd.concat([pd.read_csv(O + "/ten_epochs.csv"), pd.read_csv(O + "/rej_epochs.csv")], ignore_index=True)
TE = pd.read_csv(O + "/third_epoch.csv").set_index("fid"); PX = pd.read_csv(O + "/decam_pixel.csv").set_index("fid"); NI = pd.read_csv(O + "/nisp_candidates.csv").set_index("fid")
BT = pd.read_csv(O + "/band_test.csv").drop_duplicates("fid").set_index("fid"); KN = pd.read_csv(O + "/final_known.csv").set_index("name")
VZ = pd.read_csv(O + "/ten_vizier.csv").set_index("name") if os.path.exists(O + "/ten_vizier.csv") else pd.DataFrame()
TR = decyear(np.nanmedian(T0.r_mjd))
# SIMBAD: every object of any type in the field box in one query (the count itself is the control), matched here within 10 arcsec
G0 = pd.read_csv(W + "/ext/gaia_%s.csv" % name); bx = (0.5 * (G0.ra.min() + G0.ra.max()), 0.5 * (G0.dec.min() + G0.dec.max()), G0.ra.max() - G0.ra.min(), G0.dec.max() - G0.dec.min())
if not os.path.exists(O + "/simbad_all.csv"):
    try: tap_sync("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "SELECT main_id, otype, ra, dec, pmra, pmdec FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), BOX('ICRS', %.3f, %.3f, %.3f, %.3f)) = 1" % bx, ctx="simbad_all_" + name, tries=1, timeout=60).to_csv(O + "/simbad_all.csv", index=False)
    except Exception as e: print("SIMBAD box query failed:", str(e)[:100])
SB = pd.read_csv(O + "/simbad_all.csv") if os.path.exists(O + "/simbad_all.csv") else None
K0 = pd.read_csv(O + "/cand_known.csv").set_index("name"); K0c = open(O + "/cand_known_controls.txt").read().strip().splitlines()[-1]     # first cone run (short names), control passed
SF = pd.read_csv(O + "/simbad_field.csv")                                                                                                  # typed field query of 27_euclid_recovery.py
# effective epoch of the DECam coadd in two groups of DR10 image span, from the Gaia stars that are on track in pixels
g = PX[(PX.grp == "Gaia star") & PX.pix_on_track].join(TE[["ls_span_yr"]]); gp = np.hypot(g.g_pmra, g.g_pmdec); g["dt"] = -1e3 * (g.dx * g.g_pmra + g.dy * g.g_pmdec) / gp ** 2
DT = {False: float(g.dt[g.ls_span_yr < 6].median()), True: float(g.dt[g.ls_span_yr > 6].median())}; DTS = {False: float(mad_sigma(g.dt[g.ls_span_yr < 6])), True: float(mad_sigma(g.dt[g.ls_span_yr > 6]))}
cs = BT[BT.clean_star]; band_sc = float(np.sqrt(0.5 * (mad_sigma(cs["pmx_f062+f087"] - cs.pmx) ** 2 + mad_sigma(cs["pmy_f062+f087"] - cs.pmy) ** 2)))
ab = lambda f: 23.9 - 2.5 * np.log10(f) if f > 0 else np.nan
SHORT = {"J035338.86-492854.2": "B2", "J035403.36-490331.8": "B10", "J035409.23-493703.0": "B17", "J035445.78-494200.3": "B24", "J035442.04-494852.8": "B34", "J035529.39-492212.9": "B48", "J035556.40-493032.0": "B55",
         "J035605.09-492712.5": "B57", "J035354.31-494005.0": "B65", "J035632.75-485409.6": "B67"}
LAM = np.array([0.620, 0.869, 1.060, 1.293, 1.577, 1.842]) * 1e-6; FIL = ["f062", "f087", "f106", "f129", "f158", "f184"]      # Roman filter wavelengths (m)
TG = np.arange(2500.0, 12001.0, 25.0); RWD = 0.0127 * 6.957e8; PC = 3.0857e16


def bbfit(mags):
    """Blackbody fit to the six Roman AB magnitudes: temperature, its 1-sigma range from the fit residuals, and the
    angular radius theta (radians) with f_nu = pi B_nu theta^2. No extinction (E(B-V) about 0.01 here)."""
    ok = np.isfinite(mags); nu = 2.998e8 / LAM[ok]; best = None; chi = []
    for T in TG:
        B = 2 * 6.626e-34 * nu ** 3 / 2.998e8 ** 2 / (np.exp(6.626e-34 * nu / (1.381e-23 * T)) - 1); m0 = -2.5 * np.log10(np.pi * B / 3631e-26); off = np.mean(mags[ok] - m0); c2 = ((mags[ok] - m0 - off) ** 2).sum(); chi.append(c2)
        if best is None or c2 < best[0]: best = (c2, T, off)
    chi = np.array(chi); s2 = max(best[0] / max(ok.sum() - 2, 1), 0.03 ** 2); inr = TG[chi <= best[0] + s2]
    return best[1], inr.min(), inr.max(), 10 ** (-0.2 * best[2]), np.sqrt(best[0] / ok.sum())


rows = []; erows = []
for _, c in C.iterrows():
    t = T0.loc[c.fid]; e = EP[EP.name == c["name"]]; r = dict(name="Roman " + c["name"], short=SHORT.get(c["name"], ""), ra_roman=t.r_ra, dec_roman=t.r_dec, t_roman=round(decyear(t.r_mjd), 3), ra_euclid=t.e_ra, dec_euclid=t.e_dec, t_euclid=round(decyear(t.mjd), 3))
    r.update(pmx=t.pmx, pmy=t.pmy, pm=t.pm, pm_err=t.pm_err, S=t.S, VIS=t.mag, Y_E=ab(EU.flux_y_templfit.get(c.fid, np.nan)), J_E=ab(EU.flux_j_templfit.get(c.fid, np.nan)), H_E=ab(EU.flux_h_templfit.get(c.fid, np.nan)))
    for f in ["f062", "f087", "f106", "f129", "f158", "f184"]: r[f.upper()] = t["r_mag_" + f]
    r.update(dr10_r=c.ls_r, dr10_z=c.ls_z, dr10_type=c.ls_type)
    meas = [(t.pmx, t.pmy, t.pm_err, "Euclid VIS to Roman")]
    # band variants
    b = BT.loc[c.fid]; r.update(pmx_f062_f087=b["pmx_f062+f087"], pmy_f062_f087=b["pmy_f062+f087"], pmx_f129_f184=b["pmx_f129+f158+f184"], pmy_f129_f184=b["pmy_f129+f158+f184"])
    r["band_change"] = np.hypot(r["pmx_f062_f087"] - t.pmx, r["pmy_f062_f087"] - t.pmy); r["band_test"] = "pass" if r["band_change"] <= max(3 * band_sc, 0.3 * t.pm) else "FAIL"
    # NISP
    if c.fid in NI.index: n = NI.loc[c.fid]; r.update(nisp_pmx=n.n_pmx, nisp_pmy=n.n_pmy, nisp_err=n.n_err, nisp_test=n.nisp_verdict)
    # DECam catalogue and pixels
    te = TE.loc[c.fid]; r.update(dr10_span_yr=te.ls_span_yr, dr10_catalogue_test="on track" if te.on_track else ("static" if te.static else ("no DR10 source" if te.ls != "ok" else "neither")))
    if c.fid in PX.index and np.isfinite(PX.loc[c.fid].dx):
        p = PX.loc[c.fid]; lg = bool(te.ls_span_yr > 6); dt = DT[lg]; pe = np.hypot(1e3 * p.pos_err / dt, t.pm * DTS[lg] / dt)
        r.update(decam_dx_mas=1e3 * p.dx, decam_dy_mas=1e3 * p.dy, decam_epoch_eff=TR - dt, decam_pmx=-1e3 * p.dx / dt, decam_pmy=-1e3 * p.dy / dt, decam_pm_err=pe, decam_ratio=p.ratio, decam_pixel_test="on track" if p.pix_on_track else ("static" if p.pix_static else "neither"))
        if p.pix_on_track: meas.append((r["decam_pmx"], r["decam_pmy"], pe, "DECam pixels to Roman"))
        erows.append(dict(name=r["name"], source="DECam DR10 coadd, pixel centroid", epoch=round(TR - dt, 2), dx_mas=1e3 * p.dx, dy_mas=1e3 * p.dy, sigma_mas=1e3 * p.pos_err, note="effective epoch from Gaia stars with the same image span (+-%.1f yr)" % DTS[lg]))
    else: r["decam_pixel_test"] = "not measured"
    # VHS, Gaia
    r["vhs_test"] = "not detected"; r["further_epoch_fail"] = False
    for src, key in [("VISTA VHS", "vhs"), ("Gaia DR3", "gaia")]:
        v = e[(e.source == src) & e.x.notna()]
        if len(v):
            v = v.iloc[0]; dt = TR - v.epoch; r.update({key + "_epoch": v.epoch, key + "_pmx": -1e3 * v.x / dt, key + "_pmy": -1e3 * v.y / dt, key + "_pm_err": 1e3 * v.sig / dt})
            ex, ey = -t.pmx * dt / 1e3, -t.pmy * dt / 1e3; dtrack = np.hypot(v.x - ex, v.y - ey); dzero = np.hypot(v.x, v.y); expd = np.hypot(ex, ey)
            verdict = "uninformative" if v.sig > 0.5 * expd else ("FAIL" if (dzero < dtrack and dtrack > 3 * v.sig) else "on track")
            r[key + "_test"] = verdict; r["further_epoch_fail"] |= verdict == "FAIL"
            if verdict == "on track": meas.append((r[key + "_pmx"], r[key + "_pmy"], r[key + "_pm_err"], src + " to Roman"))
            if key == "vhs": r["vhs_note"] = v.note.split(";")[0]
    ro = e[e.source == "Roman"].sort_values("epoch")
    if len(ro) == 2: dt = ro.epoch.values[1] - ro.epoch.values[0]; r.update(roman_only_pmx=1e3 * (ro.x.values[1] - ro.x.values[0]) / dt, roman_only_pmy=1e3 * (ro.y.values[1] - ro.y.values[0]) / dt, roman_only_err=1e3 * np.hypot(ro.sig.values[0], ro.sig.values[1]) / dt, roman_dates_days=365.25 * dt)
    for _, v in e[e.x.notna()].iterrows(): erows.append(dict(name=r["name"], source=v.source, epoch=round(v.epoch, 3), dx_mas=1e3 * v.x, dy_mas=1e3 * v.y, sigma_mas=1e3 * v.sig, note=v.note))
    # combined motion: inverse-variance mean of the independent two-point motions that end at the Roman position
    w = np.array([1 / m[2] ** 2 for m in meas]); r["comb_pmx"] = float((w * [m[0] for m in meas]).sum() / w.sum()); r["comb_pmy"] = float((w * [m[1] for m in meas]).sum() / w.sum()); r["comb_err"] = float(1 / np.sqrt(w.sum()))
    r["comb_pm"] = np.hypot(r["comb_pmx"], r["comb_pmy"]); r["comb_from"] = " + ".join(m[3] for m in meas); r["comb_chi2"] = float(sum(((m[0] - r["comb_pmx"]) ** 2 + (m[1] - r["comb_pmy"]) ** 2) / m[2] ** 2 for m in meas)); r["comb_dof"] = 2 * (len(meas) - 1)
    # status by the written rules
    listed = (r["dr10_catalogue_test"] == "on track") and (r["decam_pixel_test"] == "on track") and (r["band_test"] == "pass") and (r.get("nisp_test") != "FAILS") and not r["further_epoch_fail"]
    confirmed_elsewhere = (r["decam_pixel_test"] == "on track") and (r.get("vhs_test") == "on track") and (r.get("nisp_test") == "consistent") and r["band_test"] == "pass"
    r["status"] = "candidate" if listed else ("mover outside the pre-registered list" if confirmed_elsewhere else "rejected")
    why = []
    if r["dr10_catalogue_test"] != "on track": why.append("DR10 catalogue test: " + r["dr10_catalogue_test"])
    if r["decam_pixel_test"] != "on track": why.append("DECam pixel test: " + r["decam_pixel_test"])
    if r.get("nisp_test") == "FAILS": why.append("NISP same-band motion near zero")
    if r.get("vhs_test") == "FAIL": why.append("VHS position at the Roman position")
    r["status_reason"] = "; ".join(why)
    # classes and inferred quantities, with the combined motion
    pm = r["comb_pm"] if r["status"] != "rejected" else t.pm; rz = c.ls_r - c.ls_z; blue = (t.mag - t.r_mag_f158) < 0.5
    r["VIS_F158"] = t.mag - t.r_mag_f158; r["VIS_J_E"] = t.mag - r["J_E"]; r["r_z"] = rz; r["H_VIS"] = t.mag + 5 * np.log10(pm / 1e3) + 5
    Tb, Tlo, Thi, theta, rms = bbfit(np.array([t["r_mag_" + f] for f in FIL], float)); dwd = RWD / theta / PC
    perr = r["comb_err"] if r["status"] != "rejected" else t.pm_err
    r.update(T_bb=Tb, T_bb_lo=Tlo, T_bb_hi=Thi, bb_rms_mag=rms, d_if_wd_pc=dwd, vtan_if_wd_kms=4.74 * pm / 1e3 * dwd, M_VIS_min_600kms=t.mag - 5 * np.log10(600 / (4.74 * max(pm - 3 * perr, 1.0) / 1e3)) + 5)
    if blue: r.update(cls="white-dwarf candidate", dist_pc=dwd, vtan_kms=4.74 * pm / 1e3 * dwd, dist_assumption="blackbody fit to the six Roman bands with the radius of a 0.6 Msun white dwarf (0.0127 Rsun) assumed; about 20% farther for 0.4 Msun and 30% nearer for 0.9 Msun")
    else:
        Mr_ = float(np.interp(rz, [0.9, 1.5, 2.0, 2.4, 2.8, 3.2], [8.5, 10.2, 11.6, 12.8, 14.2, 15.5])); d = 10 ** ((c.ls_r - Mr_ + 5) / 5); v = 4.74 * pm / 1e3 * d
        r.update(cls="halo subdwarf or cool white dwarf" if v > 400 else "M dwarf", dist_pc=d, vtan_kms=v, vtan_1mag_fainter_kms=v / 10 ** 0.2, vtan_2mag_fainter_kms=v / 10 ** 0.4, dist_assumption="solar-metallicity M_r from r-z (DR10), +-1 mag; nearer and slower if metal-poor")
    k = c["name"]
    if k in KN.index: r.update(catwise=KN.catwise[k], gaia_dr3=KN.gaia[k], skydex=KN.skydex[k])
    if SB is not None:
        dd = 3600 * np.hypot((SB.ra - t.r_ra) * np.cos(np.radians(t.r_dec)), SB.dec - t.r_dec); j = dd.idxmin()
        r["simbad"] = "none within 10 arcsec (%d SIMBAD objects in the field box; nearest %.0f arcsec)" % (len(SB), dd[j]) if dd[j] > 10 else "%s (%s) at %.1f arcsec" % (SB.main_id[j], SB.otype[j], dd[j])
    else:
        dd = 3600 * np.hypot((SF.ra - t.r_ra) * np.cos(np.radians(t.r_dec)), SF.dec - t.r_dec)
        typed = "not among the %d proper-motion stars, white dwarfs, brown dwarfs and low-mass stars SIMBAD lists in the field (nearest %.0f arcsec)" % (len(SF), dd.min()) if dd.min() > 10 else "%s at %.1f arcsec" % (SF.main_id[dd.idxmin()], dd.min())
        r["simbad"] = ("cone of %g arcsec: %s (%s); " % (K0.radius_arcsec[r["short"]], K0.simbad[r["short"]], K0c) if r["short"] in K0.index else "cone search NOT CHECKED (SIMBAD did not answer); ") + typed
    if len(VZ) and k in VZ.index:
        r["vizier_wd_ucd_catalogues"] = "no row returned in two runs, but the mirror's control cones were inconsistent between runs: treated as not checked"
        r["des_dr2"] = VZ.des[k] if "des" in VZ else ""
    if r["status"] == "rejected": r.update(cls="none (motion not confirmed)", dist_pc=np.nan, vtan_kms=np.nan, dist_assumption="", H_VIS=np.nan, comb_from="search motion only", d_if_wd_pc=np.nan, vtan_if_wd_kms=np.nan, M_VIS_min_600kms=np.nan, vtan_1mag_fainter_kms=np.nan, vtan_2mag_fainter_kms=np.nan)
    rows.append(r)
R = pd.DataFrame(rows); R["o"] = R.status.map({"candidate": 0, "mover outside the pre-registered list": 1, "rejected": 2}); R = R.sort_values(["o", "cls", "comb_pm"], ascending=[True, False, False]).drop(columns="o")
num = R.select_dtypes("number").columns; R[num] = R[num].round(3)
for a in ["ra_roman", "dec_roman", "ra_euclid", "dec_euclid"]: R[a] = [round(float(T0.loc[f][b]), 7) for f, b in zip(C.set_index("name").loc[[n[6:] for n in R.name]].fid, [dict(ra_roman="r_ra", dec_roman="r_dec", ra_euclid="e_ra", dec_euclid="e_dec")[a]] * len(R))]
R.to_csv(PR + "/edfs_candidates.csv", index=False); pd.DataFrame(erows).round(2).to_csv(PR + "/edfs_epochs.csv", index=False)
out = ["Field B (Roman 1062 against Euclid Q1 VIS), final table of the 15 stars without a Gaia motion that reached S >= 5",
       "status: " + ", ".join("%s %d" % (a, b) for a, b in R.status.value_counts().items()),
       "classes of the candidates: " + ", ".join("%s %d" % (a, b) for a, b in R[R.status == "candidate"].cls.value_counts().items()),
       "effective DECam coadd epoch from Gaia stars on track in pixels: image span about 5 yr: %.1f (n %d, baseline scatter %.2f yr); span about 7 yr: %.1f (n %d, scatter %.2f yr)" % (TR - DT[False], (g.ls_span_yr < 6).sum(), DTS[False], TR - DT[True], (g.ls_span_yr > 6).sum(), DTS[True]),
       "band test threshold: max(3 x %.2f mas/yr, 30%% of the motion); largest change among the candidates %.1f mas/yr" % (band_sc, R[R.status == "candidate"].band_change.max()),
       "combined motion minus search motion, candidates: median |difference| %.1f mas/yr, max %.1f; combined chi2 per degree of freedom median %.2f, max %.2f" % (
           np.hypot(R.comb_pmx - R.pmx, R.comb_pmy - R.pmy)[R.status == "candidate"].median(), np.hypot(R.comb_pmx - R.pmx, R.comb_pmy - R.pmy)[R.status == "candidate"].max(),
           (R.comb_chi2 / R.comb_dof)[R.status == "candidate"].median(), (R.comb_chi2 / R.comb_dof)[R.status == "candidate"].max()),
       "Roman dates against each other (%.0f days): motion error %.0f mas/yr per axis, so the two Roman dates decide nothing" % (R.roman_dates_days.median(), R.roman_only_err.median()), ""]
pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 70)
out.append(R[["short", "name", "status", "cls", "VIS", "VIS_F158", "r_z", "pmx", "pmy", "pm_err", "comb_pmx", "comb_pmy", "comb_err", "comb_pm", "comb_chi2", "comb_dof", "H_VIS", "dist_pc", "vtan_kms", "T_bb", "T_bb_lo", "T_bb_hi", "bb_rms_mag", "d_if_wd_pc", "vtan_if_wd_kms", "M_VIS_min_600kms"]].round(1).to_string()); out.append("")
out.append(R[["short", "name", "band_change", "band_test", "nisp_pmx", "nisp_pmy", "nisp_err", "nisp_test", "dr10_catalogue_test", "decam_pmx", "decam_pmy", "decam_pm_err", "decam_pixel_test", "vhs_epoch", "vhs_pmx", "vhs_pmy", "vhs_pm_err", "vhs_test", "status_reason"]].round(1).to_string())
open(PR + "/final_summary.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
