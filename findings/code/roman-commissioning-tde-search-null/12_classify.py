"""Classification of every object that reached tier 1 or 2, by the rules K, N, A, B, R of work/tde/RULES_tde_2026-12-12.txt (with its recorded changes).
usage: 12_classify.py <field>
Inputs (all made by earlier steps): cand.csv, geom_cand.csv, nuclear_cand.csv, cand_lightcurves.csv, sample_agn.parquet, sample_gaia.parquet,
ext/external_summary.csv, ext/brokers.csv, work/tde/known/known_<field>.csv, epsf_check.csv; optional notes.csv (oid, note, override) for facts
the tables cannot carry (each override is printed with its reason).
Output: work/tde/<field>/classification.csv and classification.txt"""
import sys, tdelib as L, bblib as B
from tdelib import np, pd, os, json
f = sys.argv[1]; OUT = L.field_dir(f); F = L.FIELDS[f]; fb, fr = F["filts"]
C = pd.read_csv(OUT + "/cand.csv"); C = C[C.kind == "real"]
G = pd.read_csv(OUT + "/geom_cand.csv"); N = pd.read_csv(OUT + "/nuclear_cand.csv"); LC = pd.read_csv(OUT + "/cand_lightcurves.csv")
A = pd.read_parquet(OUT + "/sample_agn.parquet").set_index("oid"); EE = pd.read_csv(OUT + "/epsf_check.csv").set_index("filt").ee03
X = pd.read_csv(OUT + "/ext/external_summary.csv"); Bk = pd.read_csv(OUT + "/ext/brokers.csv"); Bk = Bk.reindex(columns=list(dict.fromkeys(list(Bk.columns) + ["oid", "sep", "n_det", "first_mjd", "last_mjd", "cls"]))); K = pd.read_csv(L.WORK + "/known/known_%s.csv" % f)
notes = pd.read_csv(OUT + "/notes.csv").set_index("oid") if os.path.exists(OUT + "/notes.csv") else pd.DataFrame(columns=["note", "override"])
PC = pd.read_csv(OUT + "/pfac_colour.csv").set_index("oid") if os.path.exists(OUT + "/pfac_colour.csv") else None
thr = B.colour_ab(8000.0, fb, fr); mjd0 = LC.mjd.min(); HOSTCATS = ["COSMOS2020 Classic", "DES DR2", "Legacy Surveys DR8 photo-z (Duncan 2022)", "Legacy Surveys DR8 photo-z south", "SDSS DR16 photo", "Pan-STARRS1 DR1"]
# "sharper than a point source": D(0.2")/D(0.4") above the 99.5th percentile of injected point sources with |z| >= 20 in that filter marks a
# single-pixel event (unflagged warm pixel, cosmic-ray residue).  Added 2026-12-12 after seeing the hltds1062 list (change [5] in the rules file).
RI = pd.read_parquet(OUT + "/rows_inj.parquet"); RI = RI[(RI.kind == "real") & RI.passed & (RI.z.abs() >= 20)]; QMAX = {fl: float(RI[RI.filt == fl].q24.quantile(0.995)) for fl in (fb, fr)}
# point-like core at the low state (change [6]): Gaussian width of the low-state stack in the blue filter no more than 1.15 x the median width
# of the difference image of injected point sources in that filter
GI = pd.read_csv(OUT + "/geom_inj.csv"); PSFSIG = {fl: float(GI[(GI.filt == fl) & (GI.diff_sn02 > 20)].diff_sigma.median()) for fl in (fb, fr)}
# local calibration check (change [9]): 17_local.py
LOC = pd.read_csv(OUT + "/local_check.csv") if os.path.exists(OUT + "/local_check.csv") else pd.DataFrame(columns=["oid", "ea", "eb", "filt", "z", "z_after_local", "local_median_frac", "n_neighbours"])
rows = []
for oid, c in C.groupby("oid"):
    zb = c[["z_" + fb, "z_" + fr]].abs().max(axis=1); r = c.loc[zb.idxmax()]; i = "%s_%d" % (f, oid); d = dict(id=i, oid=oid, ra=r.ra, dec=r.dec, tier=int(c.tier.min()), galaxy=bool(r.galaxy), m04=r.m04, fwhm=r.fwhm,
        pair="%d-%d" % (r.ea, r.eb), sign="brightening" if r.sign > 0 else "fading", pairs_selected=";".join("%d-%d(%+d)" % (a, b, s) for a, b, s in zip(c.ea, c.eb, c.sign)))
    lc = LC[LC.oid == oid]; d["dates"] = ";".join(sorted(lc.date.unique()))
    for fl in (fb, fr):
        d["z_" + fl] = r.get("z_" + fl, np.nan); d["D_" + fl] = r.get("D03_" + fl, np.nan) / EE[fl]; d["eD_" + fl] = r.get("sD_" + fl, np.nan) / EE[fl]
    # colour of the change (blue minus red, AB); when the red change is below 2 sigma the colour is an upper (blue-side) limit
    Db, Dr, eb_, er = abs(d["D_" + fb]), d["D_" + fr] * np.sign(d["D_" + fb]), d["eD_" + fb], d["eD_" + fr]
    if np.isfinite(Dr) and np.isfinite(Db):
        if Dr > 2 * er: d["colour"] = -2.5 * np.log10(Db / Dr); d["colour_err"] = 1.0857 * np.hypot(eb_ / Db, er / Dr); d["colour_kind"] = "measured"
        else: d["colour"] = -2.5 * np.log10(Db / max(Dr + 2 * er, 1e-9)); d["colour_err"] = np.nan; d["colour_kind"] = "bluer than (red change < 2 sigma)"
        d["blue"] = bool(d["colour"] - (2 * d["colour_err"] if d["colour_kind"] == "measured" else 0) <= thr)
    else: d["colour"] = np.nan; d["colour_kind"] = "one filter only for this pair"; d["blue"] = None
    d["blue_threshold"] = thr
    # approximate colour from filters not taken on the same dates (pfac1084; change [10], 19_pfac_colour.py)
    if PC is not None and oid in PC.index:
        q = PC.loc[oid]; d.update(colour_approx_raw=q.colour_raw, colour_approx_raw_err=q.colour_err_raw, colour_approx_shifted=q.colour_shifted, colour_approx_shifted_err=q.colour_err_shifted, D_approx_blue=q.D_f087, D_approx_red=q.D_f129, approx_red_pair=q.f129_pair,
                                  blue_approx=(None if q.colour_kind_raw == "not available" else bool(q.blue_raw is True or q.blue_raw == True) and (q.colour_kind_shifted == "not available" or bool(q.blue_shifted == True))))
    else: d["blue_approx"] = None
    d["sharp"] = bool(any(abs(r.get("z_" + fl, 0)) >= 20 and r.get("q24_" + fl, 0) > QMAX[fl] for fl in (fb, fr))); d["q24"] = "/".join("%.2f" % r.get("q24_" + fl, np.nan) for fl in (fb, fr)); d["q24_max_point_source"] = "/".join("%.2f" % QMAX[fl] for fl in (fb, fr))
    d["n_exposures"] = "/".join(str(r.get("n_" + fl, "")) for fl in (fb, fr))
    # geometry of the best pair
    g = G[(G.oid == oid) & (G.ea == r.ea) & (G.eb == r.eb)]; n = N[(N.oid == oid) & (N.ea == r.ea) & (N.eb == r.eb)]
    if len(n):
        nb = n.loc[n.diff_sn.idxmax()]; d.update(pos_filter=nb.filt, diff_sn=nb.diff_sn, offset_host_ref=nb.ref_off_g, offset_limit=nb.ref_off_g_limit, offset_pct_of_injections=nb.ref_off_g_pct, nuclear=nb.ref_off_g_nuclear, offset_reference="host peak in the red filter of the same pair")
        if not np.isfinite(nb.ref_off_g) and np.isfinite(nb.off_g):   # no red-filter image for this pair of dates (pfac1084): host peak in the filter of the change itself
            d.update(offset_host_ref=nb.off_g, offset_limit=nb.off_g_limit, offset_pct_of_injections=nb.off_g_pct, nuclear=nb.off_g_nuclear, offset_reference="host peak in the same filter (no red-filter image for this pair)")
        d["nuclear_all_pairs"] = ";".join("%s %d-%d: %.3f/%.3f" % (q.filt, q.ea, q.eb, q.off_g, q.off_g_limit) for q in N[N.oid == oid].itertuples())
    gb = g[g.filt == fb]; d["lowstate_core_sigma"] = float(gb.hostg_sigma.iloc[0]) if len(gb) and "hostg_sigma" in gb else np.nan; d["psf_sigma"] = PSFSIG[fb]
    d["lowstate_flux"] = float(gb.low_ap03.iloc[0]) if len(gb) else np.nan
    d["pointlike_low"] = bool(np.isfinite(d["lowstate_core_sigma"]) and d["lowstate_core_sigma"] <= 1.15 * PSFSIG[fb] and d["lowstate_flux"] > 5 * abs(d["eD_" + fb]))
    if len(g) == 2 and (g.diff_sn02 > 8).all():
        d["sep_between_filters"] = float(np.hypot(g.diff_dE.diff().iloc[1], g.diff_dN.diff().iloc[1])); d["moving"] = bool(d["sep_between_filters"] > 0.10 and abs(r.get("z_" + fb, 0)) >= 5 and abs(r.get("z_" + fr, 0)) >= 5)   # both filters must show the change (added with change [8])
    else: d["sep_between_filters"] = np.nan; d["moving"] = False
    # active-nucleus indicators
    a = A.loc[oid]; x = X[X.id == i].set_index("catalogue"); bk = Bk[Bk.id == i]
    rub = bk[(bk.service == "ALeRCE LSST") & (bk.status == "found") & (bk.sep <= 0.5)].drop_duplicates("oid"); ztf = bk[(bk.service == "ALeRCE ZTF") & (bk.status == "found") & (bk.sep <= 1.0)]; tns = bk[(bk.service.str.startswith("TNS")) & (bk.status == "found")]
    prior = rub[(rub.first_mjd < mjd0 - 30) & (rub.n_det >= 5)]
    d.update(xray=bool(a.xray), milliquas=bool(a.mq), wise_agn=bool(a.wise_agn), radio=bool(a.radio), both_signs=bool(c.sign.nunique() > 1),
             rubin=";".join("%s (%d det, MJD %.1f-%.1f, %s)" % (o, nd, m1, m2, cl) for o, nd, m1, m2, cl in zip(rub.oid, rub.n_det, rub.first_mjd, rub.last_mjd, rub.cls)), rubin_prior_variability=bool(len(prior)),
             ztf=";".join(ztf.oid.astype(str)), tns=";".join(tns.oid.astype(str)), broker_status=";".join(sorted(set(bk.service + ": " + bk.status.astype(str)))))
    hc = [k for k in HOSTCATS if k in x.index and x.status[k] == "found" and x.sep[k] <= 0.5]; d["pre_event_host"] = ";".join(hc); d["host_cats_checked"] = ";".join(k for k in HOSTCATS if k in x.index and (x.status[k] == "found" or "covered" in str(x.control[k])))
    d["catalogues_not_checked"] = ";".join(k for k in x.index if "NOT CHECKED" in str(x.control[k]) or str(x.status[k]).startswith("FAILED"))
    for nm in ("SIMBAD", "NED"): d[nm.lower() + "_nearest_arcsec"] = x.sep.get(nm, np.nan) if nm in x.index else np.nan
    kk = K[(K.oid == oid) & K.in_sample]; d["transient_search"] = ";".join(kk[kk.src == "transient search"].name + " [" + kk[kk.src == "transient search"].note + "]"); d["tns_in_fields_table"] = ";".join(kk[kk.src.str.startswith("TNS")].name)
    lc = LOC[(LOC.oid == oid) & (LOC.ea == r.ea) & (LOC.eb == r.eb) & (LOC.z.abs() >= 5) & np.isfinite(LOC.z_after_local)]
    d["local_check"] = "; ".join("%s: neighbours %+.3f (n %d), z after removing it %+.1f" % (q.filt, q.local_median_frac, q.n_neighbours, q.z_after_local) for q in lc.itertuples())
    d["local_calibration"] = bool(len(lc) and (lc.z_after_local.abs() < 5).all() and (lc.local_shift_in_sigma_of_median.abs() >= 3).any())   # the neighbours' common change must itself be significant
    agn = d["xray"] or d["milliquas"] or d["wise_agn"] or d["rubin_prior_variability"] or d["both_signs"]
    if d["sharp"]: v = "single-pixel event (sharper than a point source): detector artefact"
    elif d["local_calibration"]: v = "change shared by the neighbouring objects on the sky: local calibration error (detector edge or flat-field pattern), below threshold once it is removed"
    elif d["moving"]: v = "moving object (difference source at different places in the two filters)"
    elif not d["galaxy"]: v = "compact object (star or quasar%s): not a tidal-disruption candidate" % ("; active-nucleus indicators present" if agn else "")
    elif agn: v = "nuclear variable in a galaxy with active-nucleus indicators (AGN variability)" if d.get("nuclear") is not False else "change in a galaxy with active-nucleus indicators, measured away from the host peak: not a nuclear-transient candidate, no claim"
    elif not hc: v = "transient without an established host (no pre-event catalogue object within 0.5 arcsec)"
    elif d.get("nuclear") is False: v = "off-nuclear transient (supernova candidate)"
    elif d["pointlike_low"]: v = "change in a point-like core that was already there at the low state: variable nucleus (AGN), or a transient already on at the first date; the galaxy centre cannot be taken from the low state"
    elif d["blue"] is False: v = "nuclear transient, not blue (supernova candidate)"
    elif d["blue"] is None and d["blue_approx"] is True: v = "nuclear change, blue in filters taken 5 to 7 days apart (approximate colour, change [10]); colour evolution not testable: open nuclear transient (tidal disruption event, supernova near the nucleus or AGN flare), no claim under the frozen rules"
    elif d["blue"] is None and d["blue_approx"] is False: v = "nuclear change, not blue in the approximate colour (filters taken 5 to 7 days apart): supernova candidate or AGN variability, no claim"
    elif d["blue"] is None: v = "nuclear change seen in one filter only: colour not measured, no claim"
    else: v = "nuclear transient candidate, consistent with a tidal disruption event (rules N, A, B passed)"
    d["verdict_rules"] = v; d["note"] = notes.note.get(oid, ""); ov = notes.override.get(oid, "") if "override" in notes else ""
    d["verdict"] = ov if isinstance(ov, str) and ov else v; d["verdict_overridden"] = bool(isinstance(ov, str) and ov)
    rows.append(d)
R = pd.DataFrame(rows); R = R.reindex(columns=list(dict.fromkeys(list(R.columns) + ["colour_err", "offset_host_ref", "offset_limit", "offset_pct_of_injections", "nuclear", "diff_sn", "pos_filter", "colour_approx_raw", "colour_approx_shifted"]))); R.to_csv(OUT + "/classification.csv", index=False)
with open(OUT + "/classification.txt", "w") as fo:
    def w(s): print(s); fo.write(s + "\n")
    w("%s: %d objects reached tier 1 or 2 (real comparisons).  Blue threshold %s-%s <= %.2f (8000 K observed)." % (f, len(R), fb.upper(), fr.upper(), thr))
    for r in R.itertuples():
        w("\n%s  RA %.6f Dec %+.6f  tier %d  %s (pair %s; selected pairs %s)  %s, 0.4-arcsec AB %.2f, FWHM %.2f arcsec" % (r.id, r.ra, r.dec, r.tier, r.sign, r.pair, r.pairs_selected, "galaxy" if r.galaxy else "compact", r.m04, r.fwhm))
        w("   change: %s %+.0f +- %.0f nJy (z %.1f), %s %+.0f +- %.0f nJy (z %.1f); colour %s %.2f%s (blue: %s)" % (fb.upper(), getattr(r, "D_" + fb), getattr(r, "eD_" + fb), getattr(r, "z_" + fb), fr.upper(), getattr(r, "D_" + fr), getattr(r, "eD_" + fr), getattr(r, "z_" + fr),
              r.colour_kind, r.colour, (" +- %.2f" % r.colour_err) if np.isfinite(r.colour_err) else "", r.blue))
        w("   low state in %s: core width %.3f arcsec (point source %.3f), flux %.0f nJy in 0.3 arcsec; point-like core already present: %s" % (fb.upper(), r.lowstate_core_sigma, r.psf_sigma, r.lowstate_flux, r.pointlike_low))
        w("   local check: %s; shared with neighbours: %s" % (r.local_check or "not available", r.local_calibration))
        w("   concentration D(0.2)/D(0.4) %s (point-source maximum %s); exposures per date %s; sharper than a point source: %s" % (r.q24, r.q24_max_point_source, r.n_exposures, r.sharp))
        if hasattr(r, "offset_host_ref") and np.isfinite(getattr(r, "offset_host_ref", np.nan)): w("   position: %.3f arcsec from the host peak (%s difference, S/N %.0f); limit %.3f; larger than %.0f%% of matched injections; nuclear: %s; separation between filters %.3f" % (r.offset_host_ref, r.pos_filter, r.diff_sn, r.offset_limit, 100 * r.offset_pct_of_injections, r.nuclear, r.sep_between_filters))
        w("   active nucleus: X-ray %s, Milliquas %s, WISE %s, radio %s, both signs %s, Rubin prior variability %s | pre-event host: %s" % (r.xray, r.milliquas, r.wise_agn, r.radio, r.both_signs, r.rubin_prior_variability, r.pre_event_host or "none"))
        w("   known: TNS mirror [%s]; Rubin [%s]; ZTF [%s]; transient search [%s]" % (r.tns, r.rubin, r.ztf, r.transient_search))
        if np.isfinite(getattr(r, "colour_approx_raw", np.nan)): w("   approximate colour (filters 5-7 days apart): raw %.2f +- %.2f, shifted to a common end date %.2f +- %.2f; blue in both: %s" % (r.colour_approx_raw, r.colour_approx_raw_err, r.colour_approx_shifted, r.colour_approx_shifted_err, r.blue_approx))
        if isinstance(r.note, str) and r.note: w("   note: " + r.note)
        w("   VERDICT: %s%s" % (r.verdict, ("   (rules alone: %s)" % r.verdict_rules) if r.verdict_overridden else ""))
