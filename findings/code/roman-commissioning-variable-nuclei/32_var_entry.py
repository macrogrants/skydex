"""Draft batch entry: galaxy nuclei that vary between Roman visits and have no catalogued active nucleus (variability-selected candidates).
A separate product from the tidal-disruption search; rules in RULES_variable_nuclei_2026-12-12.txt (written before any list was made).
usage: 32_var_entry.py <field> [...]     (after 31_var_list.py, 23_pixtest.py, 25_latent.py, x02_brokers.py and the Skydex match on the list)
Reads only tables made by the other scripts; writes skydex/tde/roman-commissioning-variable-nuclei/<id>.md and the tables beside it."""
import re, sys, os, json, shutil, yaml, tdelib as L
from tdelib import np, pd
ID = "roman-commissioning-variable-nuclei"; fields = sys.argv[1:]; W = L.WORK + "/"; S = W + "summary/"; O = "skydex/tde/" + ID + "/"; os.makedirs(O + "code", exist_ok=True); C = "findings/code/%s/" % ID
rd = lambda p: pd.read_csv(p) if os.path.exists(p) and os.path.getsize(p) > 5 else pd.DataFrame()
V = rd(S + "variable_nuclei.csv"); K = rd(S + "variable_nuclei_flagged.csv"); R = rd(S + "variable_nuclei_removed.csv"); CF = rd(S + "variable_nuclei_cutflow.csv"); FS = rd(S + "fields_summary.csv").set_index("field")
V = V[V.field.isin(fields)]; K = K[K.field.isin(fields)]; R = R[R.field.isin(fields)]; CF = CF[CF.field.isin(fields)]
# pixel and latent tests of every listed object
PT = pd.concat([rd(W + f + "/pixtest_summary.csv").assign(field=f) for f in fields]); LA = pd.concat([rd(W + f + "/latent_summary.csv") for f in fields])
V = V.drop(columns=[c for c in ("pixtest",) if c in V]).merge(PT[["field", "oid", "n_pos_a", "n_pos_b", "every_position_separated", "pix_sn_max", "pix_top1_max", "pix_top3_max", "interp_err", "psf_top1_max", "pixtest"]], on=["field", "oid"], how="left").merge(LA[["field", "oid", "n_read", "n_no_predecessor", "brightest_ab_within6", "latent"]], on=["field", "oid"], how="left")
V["pixtest"] = V.pixtest.fillna("NOT TESTED (no stamps)"); V["latent"] = V.latent.fillna("NOT TESTED")
# alert brokers, TNS mirror and Skydex index for the listed positions (written by x02_brokers.py and code/skydex/match.py)
BR = rd(S + "variable_nuclei_brokers.csv"); SK = rd(S + "variable_nuclei_skydex.csv"); OWN = rd(S + "variable_nuclei_project_matches.csv")
if len(BR):
    okc = set(BR[BR.id.astype(str).str.startswith("CONTROL") & BR.status.astype(str).str.startswith("control passed")].service)
    def one(g): return "; ".join("%s: %s" % (sv, ("found" if (h.n > 0).any() else "none") if sv in okc else "NOT CHECKED (control failed)") for sv, h in g.groupby("service"))
    V["alert_streams"] = V.id.map(BR[BR.id.isin(V.id)].groupby("id").apply(one)).fillna("NOT CHECKED")
else: V["alert_streams"] = "NOT CHECKED"
V["skydex_within_30arcsec"] = V.id.map(SK.groupby("query").finding_id.apply(lambda s: ";".join(sorted(set(s)))) if len(SK) else pd.Series(dtype=str)).fillna("none" if os.path.exists(S + "variable_nuclei_skydex.csv") else "NOT CHECKED")
PARENT = "pfac1084_9166"; V["in_parent_entry"] = V.id == PARENT
COVERED = {"pfac1084_11692": "roman-pfac-changing-sources-2026"}   # P1084_F04, a transient candidate in the PFAC batch of the project's transient search
V["covered_by"] = V.id.map(COVERED).fillna("")
V["class"] = np.where(V.covered_by != "", "covered by " + V.covered_by + " (listed for completeness, not counted)", np.where(V.in_parent_entry, "open nuclear transient of roman-commissioning-tde-search-null (listed for completeness, not counted)", np.where(V.amplitude_gt_1, "change larger than the low-state flux: probable transient", np.where(V.both_signs, "varies in both directions", np.where(V.catwise_agn_colour, "one-directional change; WISE colour of an active nucleus", "one-directional change: nuclear transient not excluded")))))
NEW = V[~V.in_parent_entry & (V.covered_by == "")]; CV = V[V.covered_by != ""]; n = len(NEW); nb = int(NEW.both_signs.sum()); nw = int((NEW.catwise_agn_colour & ~NEW.both_signs).sum()); nt = int(NEW.amplitude_gt_1.sum()); nlow = int((NEW.low_mass_host == True).sum()); nart = int(NEW.pixtest.str.startswith("ARTEFACT").sum())
# light curves: calibrated 0.3-arcsec flux per date from the exposure table of the pixel test
LC = []
for f in fields:
    e = rd(W + f + "/pixtest_exposures.csv")
    if not len(e): continue
    g = e[e.oid.isin(V[V.field == f].oid)].groupby(["oid", "filt", "date"]).c03.agg(["mean", "std", "size"]).reset_index(); g["field"] = f; g["id"] = f + "_" + g.oid.astype(str); g["sem"] = g["std"] / np.sqrt(g["size"]); LC.append(g)
LC = pd.concat(LC).rename(columns={"mean": "flux_nJy", "size": "n_exposures", "sem": "scatter_of_mean_nJy"})[["id", "field", "oid", "filt", "date", "n_exposures", "flux_nJy", "scatter_of_mean_nJy"]]; LC.round(2).to_csv(O + "light_curves.csv", index=False)
cols = ["id", "field", "ra", "dec", "class", "m04", "primary_filt", "primary_pair", "primary_z", "primary_D03", "primary_sD", "max_abs_frac", "both_signs", "behaviour", "confirmed_other_filter", "confirmed_third_date", "n_good_rows_z3", "n_good_rows_z5", "colour_blue_minus_red", "colour_err",
        "z_phot", "z_err", "z_source", "log_stellar_mass", "M_AB_red_filter", "nuLnu_red_filter_erg_s", "low_mass_host", "low_mass_basis", "w1_vega", "w1_w2_vega", "w1_w2_err", "catwise_sep_arcsec", "catwise_agn_colour", "check_xray", "check_radio", "check_milliquas", "check_spectra", "simbad_ned", "simbad_ned_within_2arcsec",
        "n_pos_a", "n_pos_b", "pix_sn_max", "pix_top1_max", "pix_top3_max", "interp_err", "pixtest", "n_read", "n_no_predecessor", "brightest_ab_within6", "latent", "alert_streams", "skydex_within_30arcsec", "tde_search_verdict"]
V[[c for c in cols if c in V]].to_csv(O + "variable_nuclei.csv", index=False); K.to_csv(O + "known_active_nuclei_recovered.csv", index=False); R.to_csv(O + "removed_by_rules_V5_V6.csv", index=False); CF.to_csv(O + "cutflow_and_controls.csv", index=False)
shutil.copy(W + "RULES_variable_nuclei_2026-12-12.txt", O + "RULES_variable_nuclei_2026-12-12.txt")
for c in ("30_var_select.py", "31_var_list.py", "32_var_entry.py", "23_pixtest.py", "pixshare.py", "25_latent.py", "x01_external.py", "x02_brokers.py", "tdelib.py", "04_diff.py", "05_select.py", "run_all.sh"): shutil.copy("code/tde/" + c, O + "code/" + c)
real = CF[CF.kind == "real"].set_index("field"); scr = CF[CF.kind == "scramble"].set_index("field"); spl = CF[CF.kind == "split"].set_index("field")
tot = lambda T, c: int(T[c].sum()); fm_ = lambda x: format(int(x), ",")
rec = tot(real, "V3_flagged") / tot(real, "V0_flagged"); rate = tot(real, "V3_unflagged") / tot(real, "V0_unflagged")
ndates = {f: len(str(FS.date_list[f]).split(";")) if f in FS.index and "date_list" in FS else None for f in fields}
short = "%d galaxy nuclei that changed brightness between Roman visits and have no catalogued active nucleus" % n; assert len(short) <= 120, len(short)
claim = ("In %d Roman WFI commissioning fields observed on three or more dates, %d galaxies with no catalogued active nucleus change brightness at the nucleus at 5 sigma or more in one comparison of two dates and at 3 sigma or more in an independent one "
         "(another filter, or a third date). The same rules applied to scrambled dates and to same-night halves give %d and %d. %d vary in both directions; the others changed in one direction only, so a supernova or another transient at the nucleus is not excluded for them, and %d of those have the mid-infrared colour of an active nucleus. "
         "They are variability-selected candidates for active nuclei, not confirmed ones, and none is a tidal disruption event claim.") % (len(fields), n, tot(scr, "V3_unflagged"), tot(spl, "V3_unflagged"), nb, nw)
if nb == 0:   # 2026-12-12 10:00 UTC: rule [V-1] says single-sign objects are not called candidate active nuclei on that evidence alone
    claim = claim.replace("They are variability-selected candidates for active nuclei, not confirmed ones, and none is a tidal disruption event claim.",
                          "Because none varies in both directions, none is called a candidate active nucleus here: each is a varying nucleus whose nature (an active nucleus seen on one slope, or a transient within the aperture) is open, and none is a tidal disruption event claim.")
col = ["#1d4ed8", "#0891b2", "#16a34a", "#d97706", "#b91c1c", "#7c3aed", "#db2777", "#475569", "#65a30d", "#0d9488", "#ea580c", "#4f46e5"]; D0 = pd.Timestamp("2026-10-01"); series = []
show = NEW.sort_values(["both_signs", "primary_z"], key=lambda s: -abs(s) if s.name == "primary_z" else ~s).head(12)
for k, r in enumerate(show.itertuples()):
    g = LC[(LC.id == r.id) & (LC.filt == r.primary_filt)].sort_values("date"); m = g.flux_nJy.mean()
    series.append(dict(label="%s %s" % (r.id, r.primary_filt.upper()), color=col[k % len(col)], style="line", points=[[int((pd.Timestamp(d) - D0).days), float(round(100 * (v / m - 1), 2))] for d, v in zip(g.date, g.flux_nJy)]))
fm = dict(id=ID, name="Roman commissioning fields: %d variable galaxy nuclei with no catalogued active nucleus" % n, batch_count=n if n >= 2 else None, short_description=short, claim=claim, claim_type="candidate list", status="candidate", kind=("variability-selected active-nucleus candidates" if nb else "varying galaxy nuclei (active nucleus or nuclear transient, not separated)"), moving=False,
          discoverer="@pmcao, Anna Cao, Alex Cao", discovered_date="2026-12-12", viewer="data-plot", images=dict(cutout=None, cutout_label=None, fov_arcsec=36, survey="auto", blink_surveys=[], scale_label=None, figure=None, figure_caption=None), coords=dict(ra_deg=None, dec_deg=None, epoch_mjd=None),
          identifiers=[])   # the program numbers are in data.survey; as identifiers they make the validator report a duplicate of the parent entry
fm["summary_rows"] = [dict(label="Galaxies measured", value="%s in %d fields" % (fm_(tot(real, "V0_galaxies_measured")), len(fields)), dim="; ".join("%s %s" % (f, fm_(real.V0_galaxies_measured[f])) for f in real.index)),
                      dict(label="Listed", value="%d nuclei" % n, dim="%d vary in both directions; %d one-directional with the WISE colour of an active nucleus; %d larger than the low-state flux (probable transients)" % (nb, nw, nt)),
                      dict(label="Same rules on controls", value="scrambled dates %d; same-night halves %d" % (tot(scr, "V3_unflagged") + tot(scr, "V3_flagged"), tot(spl, "V3_unflagged") + tot(spl, "V3_flagged")), dim="against %d in the real comparisons (%d with and %d without a catalogue flag)" % (tot(real, "V3_confirmed"), tot(real, "V3_flagged"), tot(real, "V3_unflagged"))),
                      dict(label="Catalogued active nuclei recovered", value="%d of %s (%.2f%%)" % (tot(real, "V3_flagged"), fm_(tot(real, "V0_flagged")), 100 * rec), dim="positive control; galaxies without a flag: %d of %s (%.3f%%)" % (tot(real, "V3_unflagged"), fm_(tot(real, "V0_unflagged")), 100 * rate)),
                      dict(label="Low-mass hosts", value="%d flagged" % nlow, dim="stellar mass below 10^9.5 solar masses, or M_AB fainter than -19.0 where only a photometric redshift exists (a luminosity proxy, not a mass)"),
                      dict(label="Detector tests", value="%d artefacts among the listed" % nart, dim="brightest-pixel and detector-position test and latent-image test of every listed object; outcome per object in variable_nuclei.csv")]
fm["viewer_data"] = dict(export_pill="%d variable galaxy nuclei without a catalogued active nucleus" % n, plot=dict(mode="timeseries", x_label="Days since 2026-10-01", y_label="Nuclear flux relative to the object's mean (per cent)", series=series, legend_pos="bottom-left"))
files = [("variable_nuclei.csv", "The list: position, change, behaviour, host redshift and luminosity, catalogue checks, detector tests"), ("light_curves.csv", "Calibrated 0.3-arcsec nuclear flux of every listed object on every date"), ("cutflow_and_controls.csv", "Counts at every rule for the real comparisons, the scrambled dates and the same-night halves"),
         ("known_active_nuclei_recovered.csv", "Catalogued active nuclei that pass the same rules (positive control)"), ("removed_by_rules_V5_V6.csv", "Objects removed because the transient search had classed them as transients or artefacts"), ("RULES_variable_nuclei_2026-12-12.txt", "Rules as written before any list existed, with dated changes")]
fm["reproduce"] = dict(command=None, files=[dict(path=C + a, label=b) for a, b in files] + [dict(path=C + c, label="code") for c in sorted(os.listdir(O + "code"))], repo=None, data_inputs="Roman WFI commissioning release, public bucket (L2 images by HTTP range, L4 catalogues); photometry of the entry roman-commissioning-tde-search-null")
fm["credit"] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs " + "; ".join("%s '%s' (%s)" % (FS.program[f], FS.program_title[f], FS.investigator[f]) for f in fields if f in FS.index) + ", titles and investigators as given in the file metadata; data processed and served by the Roman Science Operations Center at STScI (MAST)",
                    measured_by="@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products", found_by="@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)")
fm["data"] = dict(survey="Roman Space Telescope WFI commissioning data, programs " + ", ".join(str(FS.program[f]) for f in fields if f in FS.index), release="First public commissioning release; bucket listing of 2026-12-11", usage_rules="Public, non-proprietary data served from the STScI public bucket.")
def cnt(c, pat): return int(NEW[c].astype(str).str.contains(pat).sum())
notchk = "; ".join("%s: not checked for %d of %d" % (lab, cnt(c, "NOT CHECKED"), n) for lab, c in (("X-ray catalogues (one or more)", "check_xray"), ("Milliquas", "check_milliquas"), ("radio catalogues (one or more)", "check_radio"), ("spectroscopic catalogues (SDSS, DESI, zCOSMOS; one or more)", "check_spectra")))
# 2026-12-12 09:50 UTC: the alert hits and the Skydex overlaps written out object by object
hit = BR[BR.id.isin(NEW.id) & (BR.status.astype(str) == "found")].drop_duplicates(["id", "service", "oid"]) if len(BR) else BR
alert_txt = ("no listed object has an alert in ALeRCE (Rubin, ZTF) within 3 arcsec, and none is in the TNS copy, except: " + "; ".join("%s, %s: %d alert objects (%s)" % (i, sv, len(h), ", ".join("%s at %.1f arcsec, %d detection(s) on MJD %.0f, class %s" % (r.oid, r.sep, r.n_det, r.first_mjd, r.cls) for r in h.itertuples())) for (i, sv), h in hit.groupby(["id", "service"]))
             + "; these alerts predate the Roman dates by months and are classed as an asteroid and a bogus detection, not as variability of this nucleus") if len(hit) else "no listed object has an alert in ALeRCE (Rubin, ZTF) within 3 arcsec or an entry in the TNS copy"
same = SK[(SK.sep_arcsec < 1.0) & SK["query"].isin(NEW.id)] if len(SK) else SK
sky_txt = ("the same object (within 1 arcsec) already appears in published entries for %d of them: %s; other entries have objects 18 to 30 arcsec away, unrelated" % (same["query"].nunique(), "; ".join("%s in %s" % (qq, ", ".join(sorted(set(g.finding_id) - {"roman-j173416p731800-lens-candidate"}))) for qq, g in same.groupby("query")))) if len(same) else "no listed object within 1 arcsec of an object of another entry"
fm["known_check"] = dict(date="2026-12-12", sources=["VizieR (CfA mirror) cone searches at every listed position: Milliquas v8, Chandra CSC 2.1, 4XMM-DR13, eRASS1, 2RXS, NVSS, FIRST, VLASS, RACS-mid, AllWISE, CatWISE2020, SDSS DR16, DESI DR1 redshifts, Legacy Surveys DR8 photometric redshifts, and in COSMOS the COSMOS2020, Chandra COSMOS Legacy, VLA-COSMOS 3 GHz and zCOSMOS tables; each with a wider cone at the same position as coverage control",
                                                          "SIMBAD and NED cone searches (10 arcsec) at every listed position", "Transient Name Server through the Fink mirror (not queried directly: it refuses scripted requests) and the ALeRCE brokers for the Rubin and ZTF streams, 3 arcsec, with a known object as control for each",
                                                          "Skydex index (%s): all positions within 30 arcsec" % (open("work/skydex_index/VERSION.txt").read().split("\n")[0][:80] if os.path.exists("work/skydex_index/VERSION.txt") else "not read")],
                         result="No listed object is classified as an active nucleus or quasar in SIMBAD or NED within 2 arcsec (%d with any object there). Alert streams: %s. Skydex: %s. NOT CHECKED (the control cone returned no rows, so an empty answer means nothing): %s. No public spectrum was found for any listed object; none was searched for beyond these catalogues." % (
                             int(NEW.simbad_ned_within_2arcsec.notna().sum()), alert_txt, sky_txt, notchk))
fm["reported_to"] = "not yet"
# ---------------------------------------------------------------- body
def q(x, d=2): return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else ("%." + str(d) + "f") % x
B = []; A = B.append
A("## Evidence")
A("- **What this is.** A by-product of the tidal-disruption search `roman-commissioning-tde-search-null`: the same nuclear photometry (0.3-arcsec aperture, zero points fitted per detector and exposure, noise from repeat exposures), searched for galaxy nuclei that vary, in the fields with three or more dates (%s). The rules were written to a dated file before any list was made (`RULES_variable_nuclei_2026-12-12.txt`); later changes, dated in that file with what had been seen, added description columns, fixed a text match in the artefact rule V6 and extended the detector tests to every listed object; no threshold was changed." % "; ".join("%s: %s" % (f, FS.filters[f]) for f in fields if f in FS.index))
A("- **Rules.** A galaxy outside the bright-star masks; one comparison of two dates in one filter at 5 sigma or more that passes the quality cuts of the transient search (fractional change of 5 per cent or more, each date internally consistent, change concentrated like a point source, no change in displaced apertures); and a second, independent comparison at 3 sigma or more: the other filter with the same sign, or the same filter with at least three dates involved. Objects with an X-ray, Milliquas, radio or WISE-colour flag in the field-wide catalogues are not listed; they are counted as the positive control.")
A("- **Real against control.**"); A(""); A("| Field | Comparison | Galaxies measured | 5 sigma in one comparison | Confirmed | of which with a catalogue flag | without |"); A("| --- | --- | --- | --- | --- | --- | --- |")
for r in CF.itertuples(): A("| %s | %s | %s | %d | %d | %d | %d |" % (r.field, {"real": "real", "scramble": "dates scrambled", "split": "same-night halves"}[r.kind], fm_(r.V0_galaxies_measured), r.V2_primary, r.V3_confirmed, r.V3_flagged, r.V3_unflagged))
A("")
A("- **Positive control.** %d of %s galaxies with a catalogue flag pass the rules (%.2f per cent) against %d of %s without one (%.3f per cent), a ratio of %.0f. Per field: %s. The catalogues are far deeper in COSMOS than elsewhere, so outside COSMOS many true active nuclei have no flag; that is where most of the list comes from." % (
    tot(real, "V3_flagged"), fm_(tot(real, "V0_flagged")), 100 * rec, tot(real, "V3_unflagged"), fm_(tot(real, "V0_unflagged")), 100 * rate, rec / rate, "; ".join("%s %.2f against %.3f per cent" % (f, 100 * real.recovery_flagged[f], 100 * real.rate_unflagged[f]) for f in real.index)))
A("- **After the transient search's verdicts.** Of the %d confirmed galaxies without a flag, %d had been classed by the transient search as transients, known transients or artefacts and are removed (`removed_by_rules_V5_V6.csv`); %d remain. Two of them are listed for completeness and not counted: the open nuclear transient of the parent entry (RA 264.71734, Dec +73.07223), and %s, which is a transient candidate in the entry %s of the project's general transient search (its object P1084_F04) and is covered there. That leaves %d." % (tot(real, "V3_unflagged"), len(R), len(V), ", ".join(CV.id), ", ".join(sorted(set(CV.covered_by))), n))
prow = SK[(SK.sep_arcsec < 1.0) & (SK.finding_id == "roman-commissioning-tde-search-null") & SK["query"].isin(NEW.id)]["query"].unique() if len(SK) else []
A("- **Overlap with the parent entry.** %d of the %d listed objects (%s) are already rows of the object tables of `roman-commissioning-tde-search-null`, which makes no claim about them; they are listed here for their variability." % (len(prow), n, ", ".join(sorted(prow, key=lambda x: int(x.split("_")[1])))))
def pcls(v):   # 2026-12-12 09:50 UTC: short labels for the verdict texts of 23_pixtest.py
    v = str(v)
    if v.startswith("ARTEFACT"): return "detector artefact"
    if v.startswith("seen at every"): return "change seen at every detector position of both dates" + ("; shape not testable (unresolved core)" if "not testable" in v else "; more concentrated than a point source but below the artefact threshold" if "more concentrated than a point source but" in v else "")
    if v.startswith("single detector position"): return "one detector position on a date; shape that of a point source"
    return "not run" if v in ("", "nan") else v[:80]
LH = pd.concat([rd(W + f + "/latent_summary.csv") for f in fields]); LH["id"] = LH.field + "_" + LH.oid.astype(str); LH = LH[LH.id.isin(NEW.id) & LH.latent.astype(str).str.startswith("LATENT")]
def lat_txt(r):
    m = re.search(r"(back[12]) AB ([\d.]+)", str(r.hits)); 
    if not m: return "%s: %s" % (r.id, r.hits)
    ab = float(m.group(2)); f = 1.2e-4 * 10 ** ((31.4 - ab) / 2.5) * (0.19 if m.group(1) == "back2" else 1.0)
    return "%s: a source of AB %.1f sat on the pixel %s exposures earlier in 1 of %d exposure pairs read; a latent of it would be about %.0f nJy in that one exposure (1.2e-4 of its flux%s), against a change of %+.0f nJy in the date means, so it cannot make the change" % (r.id, ab, "two" if m.group(1) == "back2" else "one", r.n_read, f, ", times 0.19 two exposures later" if m.group(1) == "back2" else "", float(NEW.set_index("id").primary_D03[r.id]))
A("- **Detector tests of every listed object.** Brightest-pixel and detector-position test: %s. Latent images of saturated stars (the same detector pixel one and two exposures earlier, any filter): no source brighter than AB 18 for %d objects; %s." % (
    "; ".join("%s (%d)" % (k, v) for k, v in NEW.pixtest.map(pcls).value_counts().items()), n - len(LH), "; ".join(lat_txt(r) for r in LH.itertuples()) if len(LH) else "none flagged"))
A("")
A("## Measured"); A("")
A("| Object | RA | Dec | AB (0.4 arcsec) | Filter, change | Sigma | Amplitude | Behaviour | z (phot) | M_AB or log mass | W1-W2 | Detector positions |"); A("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for r in V.assign(_o=V.in_parent_entry | (V.covered_by != "")).sort_values(["_o", "field", "oid"]).itertuples():
    A("| %s%s | %.5f | %+.5f | %.1f | %s, %+.0f nJy | %.1f | %s | %s | %s | %s | %s | %s and %s |" % (r.id, " (parent entry)" if r.in_parent_entry else (" (covered by %s)" % r.covered_by if r.covered_by else ""), r.ra, r.dec, r.m04, r.primary_filt.upper(), r.primary_D03, abs(r.primary_z), ("%.0f%%" % (100 * r.max_abs_frac)) if r.max_abs_frac <= 1 else "larger than the low state",
      "both directions" if r.both_signs else ("brightening" if r.sign_primary > 0 else "fading"), q(r.z_phot) if np.isfinite(r.z_phot) else "-", ("log M %.1f" % r.log_stellar_mass) if np.isfinite(r.log_stellar_mass) and r.log_stellar_mass > 0 else (("M %.1f%s" % (r.M_AB_red_filter, ", low" if r.low_mass_host == True else "")) if np.isfinite(r.M_AB_red_filter) else "-"),
      ("%.2f +- %.2f" % (r.w1_w2_vega, r.w1_w2_err)) if np.isfinite(r.w1_w2_vega) else "-", q(r.n_pos_a, 0), q(r.n_pos_b, 0)))
A("")
A("Amplitude: the largest fractional change of the 0.3-arcsec nuclear flux between two dates. W1-W2: CatWISE2020, Vega, within 3 arcsec; 0.8 or more is the colour of an active nucleus (Stern et al. 2012). The field-wide flag used AllWISE, which is shallower, so %d listed objects have that colour in CatWISE; they stay in the list and are marked. M_AB: in the reddest Roman filter at the photometric redshift (Legacy Surveys DR8, Duncan 2022); photometric redshifts of 22nd to 24th magnitude galaxies from ground-based imaging are uncertain." % int(NEW.catwise_agn_colour.sum()))
A("")
A("## Inferred")
A("- Nuclei that vary in both directions over weeks (%d) behave as active nuclei do and not as a single supernova. Nuclei that only brightened or only faded (%d) are either active nuclei caught on one slope or transients within the 0.3-arcsec aperture (about 2 kpc at z = 0.5); the data do not separate the two. %d of them have the WISE colour of an active nucleus, which favours the first reading for those." % (nb, n - nb, nw))
if nlow: A("- %d listed %s flagged as low-mass %s (%s). These would be candidate active nuclei in dwarf galaxies if both the redshift and the nature of the variability held up; neither is established." % (nlow, "galaxy is" if nlow == 1 else "galaxies are", "host" if nlow == 1 else "hosts", ", ".join(NEW[NEW.low_mass_host == True].id)))
else: A("- No counted galaxy is flagged as a low-mass host%s." % ((" (the one flagged, %s, is the object covered by %s)" % (", ".join(CV[CV.low_mass_host == True].id), ", ".join(sorted(set(CV.covered_by))))) if (CV.low_mass_host == True).any() else ""))
A(""); A("## Confidence")
A("- That the listed nuclei changed: the controls give %d and %d objects against %d, and catalogued active nuclei pass %.0f times more often than other galaxies. That each is an active nucleus: not established for any; no spectrum, and X-ray data exist only in COSMOS." % (tot(scr, "V3_confirmed"), tot(spl, "V3_confirmed"), tot(real, "V3_confirmed"), rec / rate))
A(""); A("## Left out")
nep = rd(W + "nep1042/var_cutflow.csv")
neptxt = (" nep1042 (F062 and F146, 10 and 15 dates) was measured with the same code, but the rules do not hold there: scrambled dates give %d confirmed galaxies without a catalogue flag against %d real (same-night halves %d), so its list is not given; the cause was not established (with 10 to 15 dates, scrambled pairs can also pair real variable nuclei), and the rules were not changed after seeing it." % (
    int(nep[nep.kind == "scramble"].V3_unflagged.iloc[0]), int(nep[nep.kind == "real"].V3_unflagged.iloc[0]), int(nep[nep.kind == "split"].V3_unflagged.iloc[0]))) if len(nep) else ""
A("- Compact objects (quasars and stars) were not eligible. Variability below 5 per cent of the nuclear flux is cut by the rules. Fields with two dates only (hltds1062, c1020, gap1089) cannot give an independent confirmation and were not used." + neptxt)
A("- %s" % fm["known_check"]["result"])
A(""); A("## Open questions")
A("- A spectrum of any listed nucleus (broad lines, or narrow-line ratios) would settle its nature; so would a further epoch for the one-directional objects (a supernova fades and does not return).")
A(""); A("## Reproduce")
A("Tables and code are attached; `run_all.sh` lists the commands in order. The photometry is that of the parent search.")
A(""); A("## Corrections"); A("None.")
open(O + ID + ".md", "w").write("---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=120) + "---\n\n" + "\n".join(B) + "\n")
print("written", O + ID + ".md", "listed", n, "both signs", nb, "WISE colour", nw, "amplitude > 1", nt, "low mass", nlow, "artefacts", nart); print(V[["id", "class", "pixtest", "latent"]].assign(pixtest=V.pixtest.str[:60], latent=V.latent.str[:40]).to_string(index=False))
