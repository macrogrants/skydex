"""Draft Skydex entry for the null result of the nuclear-transient (tidal disruption event) search, with its plot series and table bundle.
Every number in the text is read here from a file written by an earlier step (work/tde/summary/, work/tde/<field>/, work/tde/expected/).
usage: 20_make_entry.py <field> [...]         (run 18_fieldsummary.py with the same fields first)
Output in skydex/tde/<ID>/: <ID>.md, plot_series.json, tables_common.txt / tables_<field>.txt / external_<field>.txt (minor tables concatenated, each under a line
'### <original name>'),
and copies of the main tables.  Cutouts are made by 16_assets.py."""
import os, sys, glob, shutil
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import numpy as np, pandas as pd, yaml, json, tdelib as L
ID = "roman-commissioning-tde-search-null"; O = "skydex/tde/" + ID; os.makedirs(O, exist_ok=True); W = L.WORK; fields = sys.argv[1:]
FS = pd.read_csv(W + "/summary/fields_summary.csv").set_index("field").loc[fields]; AO = pd.read_csv(W + "/summary/all_objects.csv"); AO = AO[AO.field.isin(fields)]
KR = pd.read_csv(W + "/summary/known_recovery.csv"); EX = pd.read_csv(W + "/expected/expected.csv"); EX = EX[EX.field.isin(fields)]; LUM = pd.read_csv(W + "/luminosity.csv")
IDX = open(W + "/skydex/index_version.txt").read().split("\n"); IDXC = IDX[0].split()[2][:8]; IDXN = IDX[1].split()[-1]; NAME = {"cosmos1049": "COSMOS (program 1049)", "c1020": "program 1020 field", "hltds1062": "HLTDS demonstration field (program 1062)", "pfac1084": "PFAC deep field (program 1084)"}
SHORT = {"cosmos1049": "COSMOS", "c1020": "1020", "hltds1062": "1062", "pfac1084": "1084"}
def filt_dates(f):
    return "; ".join("%s on %s" % (fl.upper(), ", ".join(str(FS.loc[f, "dates_" + fl]).split(";"))) for fl in L.FIELDS[f]["filts"])
ngal = int(FS.galaxies_searched.sum()); ncomp = int(FS.compact_searched.sum()); nf = len(fields); area = float(FS.area_deg2.sum())
byM = EX.groupby("model", sort=False)[["N_expected", "N_z_lt_0p5", "N_z_lt_1"]].sum(); base = byM[byM.index.str.startswith("baseline")].iloc[0]; nexp = float(base.N_expected); nlo, nhi = float(byM.N_expected.min()), float(byM.N_expected.max())
gal = AO[AO.galaxy.astype(bool)]; comp = AO[~AO.galaxy.astype(bool)]
def cnt(k): return int(FS[k].sum())
def vcount(df, pat): return int(df.verdict.str.contains(pat, case=False, regex=True).sum())
n_agn = vcount(gal, "active-nucleus indicators|AGN type"); n_art = vcount(AO, "artefact|single-pixel|calibration error"); n_known = vcount(AO, "known transient"); n_tde = vcount(AO, "consistent with a tidal disruption event \\(rules")
def obj(i): return AO[AO.id == i].iloc[0]
def lum(i, k=0): return LUM[LUM.id == i].iloc[k]
V2 = pd.read_csv(W + "/v2_zp/hltds1062/cand.csv"); V2 = V2[(V2.kind == "real") & V2.tier.isin([1, 2])]; v2n, v2up, v2dn = V2.oid.nunique(), int((V2.sign > 0).sum()), int((V2.sign < 0).sum())
CC = pd.concat([pd.read_csv(L.field_dir(f) + "/cand.csv").assign(field=f) for f in fields]); ctl_c = CC[CC.kind.isin(["scramble", "split"]) & CC.tier.isin([1, 2])]; ctl_lo, ctl_hi = (float(ctl_c.m04.min()), float(ctl_c.m04.max())) if len(ctl_c) else (np.nan, np.nan)
n_pix = vcount(comp, "single-pixel"); nchg = sum(1 for l in open(W + "/RULES_tde_2026-12-12.txt") if l.strip().startswith("[") and l.strip()[1:2].isdigit())
LG = pd.read_csv(L.field_dir("c1020") + "/ext/legacy_dr10.csv").set_index("id").loc["c1020_6690"]; FCK = pd.read_csv(L.field_dir("c1020") + "/ext/frame_check_gal_summary.csv").iloc[0]
pe = FS[[c for c in FS.columns if c.startswith("pos_err68_")]].values.ravel(); pe = pe[np.isfinite(pe)]
sp = lambda v: (lambda a: max(a) - min(a))([float(x) for x in str(v).split(";")])
spr_b = [sp(FS.loc[f, "rel_flux_by_date_" + L.FIELDS[f]["filts"][0]]) for f in fields if "f062" in L.FIELDS[f]["filts"]]; spr_r = [sp(FS.loc[f, "rel_flux_by_date_" + L.FIELDS[f]["filts"][1]]) for f in fields if "f062" in L.FIELDS[f]["filts"]]
PF = "pfac1084" in fields; LD = pd.read_csv(W + "/summary/leads_recovery.csv"); LDn = LD[LD.lead_verdict.str.contains("nuclear brightening")]
if PF: P9 = obj("pfac1084_9166"); A7 = obj("pfac1084_6207")
def klass(v):
    v = v.lower()
    for k, pat in (("artefact", "artefact|single-pixel|calibration error"), ("moving", "moving object"), ("known", "known transient"), ("open", "open nuclear transient|remain open"), ("agn", "active-nucleus|agn type|point-like core|agn variability"),
                   ("nohost", "without an established host|without a resolved host"), ("off", "off-nuclear|off-centre|outside the positional"), ("notblue", "not blue|red|redden|rule b"), ("onefilter", "one filter only")):
        if any(q in v for q in pat.split("|")): return k
    return "other"
KL = gal.verdict.map(klass).value_counts(); kl = lambda k: int(KL.get(k, 0))
# ------------------------------------------------------------------ plot series: efficiency against magnitude
COL = ["#257de0", "#f47230", "#2aa56b", "#9b5de5"]; series = []
for c, f in zip(COL, fields):
    e = pd.read_csv(L.field_dir(f) + "/eff_object.csv"); e = e[e.by == "all"]
    series.append(dict(label="%s, %s" % (SHORT[f] if f != "cosmos1049" else "COSMOS", L.FIELDS[f]["filts"][0].upper()), color=c, style="line",
                       points=[[round((r.mag_lo + r.mag_hi) / 2, 2), round(float(r.eff_tier12), 3), round(float(np.sqrt(max(r.eff_tier12 * (1 - r.eff_tier12), 1e-4) / r.n)), 3)] for r in e.itertuples()]))
json.dump(series, open(O + "/plot_series.json", "w"), indent=1)
# ------------------------------------------------------------------ front matter
short = "No tidal disruption event among %s galaxy nuclei in %d repeat-visit Roman fields; %.2f expected" % ("{:,}".format(ngal), nf, nexp); assert len(short) <= 120, len(short)
A6 = obj("c1020_6690"); H9 = obj("hltds1062_9197"); C2 = obj("cosmos1049_23349")
cut = lambda f, lab: dict(src="findings/assets/%s/%s" % (ID, f), label=lab)
fm = dict(id=ID, name="Roman commissioning fields: no tidal disruption event in %s galaxy nuclei" % "{:,}".format(ngal), batch_count=None, short_description=short,
          claim=("A search for a new, brightening or fading point source at the nuclei of %s galaxies in %d Roman WFI commissioning fields observed on two to four dates finds no object that meets the pre-set conditions for a "
                 "tidal disruption event candidate (nuclear within the measured positional error, no sign of an active nucleus, blue). " + ("In the one field where the colour condition could not be applied as written, because the two filters were "
                 "taken on different dates, one galaxy shows a blue brightening at its nucleus over two months; it is listed as an open nuclear transient for which a tidal disruption event, a flare of an active nucleus and a supernova near the nucleus all remain possible. " if PF else "") + "With the efficiency measured from injected sources, a published luminosity "
                 "function predicts %.2f detections (%.2f to %.2f over the light-curve and temperature ranges tried), so finding none is the expected outcome and sets no limit on the rate.") % ("{:,}".format(ngal), nf, nexp, nlo, nhi),
          claim_type="null-result", status="candidate", kind="tidal-disruption-event-search-null-result", moving=False, discoverer="@pmcao, Anna Cao, Alex Cao", discovered_date="2026-12-12", viewer="data-plot",
          images=dict(cutout=None, cutout_label=None, cutouts=[
              cut("c1020_6690_f062_low.webp", "Closest object 1 (RA %.5f, Dec %+.5f): F062, 2026-10-24, N up, E left" % (A6.ra, A6.dec)), cut("c1020_6690_f062_high.webp", "Closest object 1: F062, 2026-11-01"), cut("c1020_6690_f062_diff.webp", "Closest object 1: F062 difference (later minus earlier)"),
              cut("hltds1062_9197_f062_high.webp", "Closest object 2 (RA %.5f, Dec %+.5f): F062, 2026-09-29" % (H9.ra, H9.dec)), cut("hltds1062_9197_f062_low.webp", "Closest object 2: F062, 2026-10-11"), cut("hltds1062_9197_f062_diff.webp", "Closest object 2: F062 difference (earlier minus later)"),
              cut("cosmos1049_23349_f062_low.webp", "Closest object 3 (RA %.5f, Dec %+.5f): F062, 2026-11-12" % (C2.ra, C2.dec)), cut("cosmos1049_23349_f062_high.webp", "Closest object 3: F062, 2026-12-08"), cut("cosmos1049_23349_f062_diff.webp", "Closest object 3: F062 difference (later minus earlier)")] + ([
              cut("pfac1084_9166_f087_low.webp", "Open nuclear transient (RA %.5f, Dec %+.5f): F087, 2026-10-14" % (P9.ra, P9.dec)), cut("pfac1084_9166_f087_high.webp", "Open nuclear transient: F087, 2026-12-06"),
              cut("pfac1084_9166_f087_diff.webp", "Open nuclear transient: F087 difference (later minus earlier)"), cut("pfac1084_9166_f129_diff.webp", "Open nuclear transient: F129 difference, 2026-12-01 minus 2026-10-07")] if PF else []),
              crosshair=False, fov_arcsec=2.25, survey="auto", blink_surveys=[], scale_label='2.25" across, 0.055"/pixel', figure=None, figure_caption=None),
          coords=dict(ra_deg=None, dec_deg=None, epoch_mjd=None),
          identifiers=["Roman WFI program %s" % FS.loc[f, "program"] for f in fields])
rows = [dict(label="Searched", value="%s galaxy nuclei, %d fields" % ("{:,}".format(ngal), nf), dim="%.2f square degrees outside bright-star masks; %s compact objects measured too but not eligible" % (area, "{:,}".format(ncomp)))]
rows.append(dict(label="Above threshold", value="%d galaxies" % len(gal), dim="galaxy and date-pair combinations: %d in two filters, %d in one; scrambled dates: %d and %d; same-night halves: %d and %d" % ((cnt("tier1_ext_real"), cnt("tier2_ext_real")) + (cnt("tier1_ext_scramble"), cnt("tier2_ext_scramble"), cnt("tier1_ext_split"), cnt("tier2_ext_split")))))
rows.append(dict(label="Passing all three conditions", value="%d" % n_tde, dim="nuclear within the positional limit, no active-nucleus sign, blue; after the checks listed in Evidence"))
if PF: rows.append(dict(label="Open nuclear transient", value="RA %.5f, Dec %+.5f" % (P9.ra, P9.dec), dim="F087 +%.0f +- %.0f nJy and F129 +%.0f nJy at the nucleus of a red galaxy; no claim under the pre-set rules" % (P9.D_approx_blue, P9.eD_f087, P9.D_approx_red)))
rows.append(dict(label="50% recovery of an injected nuclear source", value="; ".join("%s %.1f" % (SHORT[f] if f != "cosmos1049" else "COSMOS", FS.loc[f, "eff50_AB"]) for f in fields if np.isfinite(FS.loc[f, "eff50_AB"])) + " AB", dim="magnitude of the new source in %s; plateau %s" % ("/".join(sorted(set(L.FIELDS[f]["filts"][0].upper() for f in fields))), ", ".join("%.2f" % FS.loc[f, "eff_plateau"] for f in fields))))
rows.append(dict(label="Expected number of events", value="%.2f" % nexp, dim="%.2f to %.2f over the cases tried; %.2f at z < 0.5; luminosity function of Yao et al. 2023" % (nlo, nhi, float(base.N_z_lt_0p5))))
rows.append(dict(label="Differential photometry floor", value="; ".join("%s %s %.1f%%" % (SHORT[f] if f != "cosmos1049" else "COSMOS", L.FIELDS[f]["filts"][0].upper(), 100 * FS.loc[f, "scatter_%s_ext_19_20" % L.FIELDS[f]["filts"][0]]) for f in fields), dim="scatter of the fractional change of galaxies of AB 19 to 20 between dates"))
fm["summary_rows"] = rows
fm["viewer_data"] = dict(export_pill="No tidal disruption event in %s Roman galaxy nuclei; %.2f expected" % ("{:,}".format(ngal), nexp),
                         plot=dict(mode="line", x_label="AB magnitude of the injected nuclear point source (blue filter of the field)", y_label="Fraction recovered by the frozen rules", y_ref=0.5, series=series, legend_pos="bottom-left"))
C = "findings/code/" + ID + "/"
files = [("RULES_tde_2026-12-12.txt", "Selection and classification rules as frozen, with nine dated changes and whether each came after seeing results"), ("RULES_tde_2026-12-12.json", "Thresholds"),
         ("literature.txt", "Published values used, with the page each was read from"), ("fields_summary.csv", "Per field: dates, counts, controls, efficiency, floors, positional accuracy, expected number"),
         ("all_objects.csv", "Every object above threshold in every field with its measurements, checks and verdict"), ("expected.csv", "Expected number of events per field and model"), ("expected.txt", "The calculation behind expected.csv, spelled out"),
         ("luminosity.csv", "Luminosity of the change of the closest objects at the host's catalogue redshift"), ("known_recovery.csv", "Known transients and transient-search candidates that are sample objects, and what this search measured for them"), ("leads_recovery.csv", "Leads passed on by our general transient search, run through the rules of this search"),
         ("tables_common.txt", "Minor tables concatenated, each under a line '### name': program metadata, host redshifts, the three pilot leads, Skydex index matches")] + [("tables_%s.txt" % f, "%s: cut flows, efficiency by magnitude, PSF check, noise model, scatter floors, calibration by date, positional accuracy, AGN recovery, local checks, nuclear test, light curves, notes, verdicts, known objects" % NAME[f]) for f in fields] + [("external_%s.txt" % f, "%s: geometry of each object, alert-broker answers and catalogue answers with their coverage controls" % NAME[f]) for f in fields] + [
         ("plot_series.json", "The plotted efficiency curves"), ("run_all.sh", "Commands in order")]
files += [(os.path.basename(p), "Code") for p in sorted(glob.glob("code/tde/*.py"))]
fm["reproduce"] = dict(command="sh findings/code/%s/run_all.sh" % ID, files=[dict(path=C + a, label=b) for a, b in files], repo=None,
                       data_inputs="Roman WFI L2 calibrated images (read by HTTP range request) and L4 per-exposure catalogues of programs %s from the public bucket s3://stpubdata/roman/public/ (anonymous), as listed on 2026-12-11; Gaia DR3 for the star mask; catalogue and broker queries as logged in the external_*.txt files" % ", ".join(FS.program.astype(str)))
fm["credit"] = dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs " + "; ".join("%s '%s' (%s)" % (FS.loc[f, "program"], FS.loc[f, "program_title"], FS.loc[f, "investigator"]) for f in fields) + ", titles and investigators as given in the file metadata; data processed and served by the Roman Science Operations Center at STScI (MAST)",
                    measured_by="@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products", found_by="@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)")
fm["data"] = dict(survey="Roman Space Telescope WFI commissioning data, programs " + ", ".join(FS.program.astype(str)), release="First public commissioning release; bucket listing of 2026-12-11", usage_rules="Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.")
BK = pd.concat([pd.read_csv(L.field_dir(f) + "/ext/brokers.csv").assign(field=f) for f in fields]); ctl = BK[BK.id.astype(str).str.startswith("CONTROL")]
ctl_txt = "; ".join("%s %s" % (s, "passed in all %d runs" % len(g) if (g.status == "control passed").all() else "FAILED in %d of %d runs" % ((g.status != "control passed").sum(), len(g))) for s, g in ctl.groupby("service"))
XS = pd.concat([pd.read_csv(L.field_dir(f) + "/ext/external_summary.csv").assign(field=f) for f in fields]); nc = XS[XS.control.astype(str).str.contains("NOT CHECKED") | XS.status.astype(str).str.startswith("FAILED")]
n500 = sum(int(pd.read_csv(q).status.astype(str).str.startswith("FAILED").sum()) for f in fields for q in glob.glob(L.field_dir(f) + "/ext/legacy_dr10.csv")); npos = XS.id.nunique(); nc_all = sorted(k for k, g in nc.groupby("catalogue") if g.id.nunique() >= XS[XS.catalogue == k].id.nunique()); nc_some = ["%s (%d of %d)" % (k, g.id.nunique(), XS[XS.catalogue == k].id.nunique()) for k, g in nc.groupby("catalogue") if k not in nc_all]
nc_txt = "at every position queried: " + ", ".join(nc_all) + "; at some positions (a survey that does not cover the field gives the same answer): " + ", ".join(nc_some)
fm["known_check"] = dict(date="2026-12-12", sources=[
    "Transient Name Server, checked through the Fink mirror (not queried directly: it refuses scripted requests), every object above threshold, 3 arcsec, 2026-12-12; controls (TNS mirror: a 10 arcsec cone at 263.03981 +73.05540 must return AT 2026amvp; Rubin and ZTF: a known object must come back): " + ctl_txt,
    "ALeRCE brokers for the Rubin and ZTF alert streams, every object above threshold, 2026-12-12; controls on known objects as above" + ("; the Rubin stream cannot contain the PFAC field (declination +73, never above the horizon of a site at latitude -30), so an empty answer there is not a test" if PF else ""),
    "SIMBAD and NED cone searches (10 arcsec) for every object above threshold, 2026-12-12",
    "VizieR (CfA mirror) cone searches of Gaia DR3, Pan-STARRS1, SDSS DR16, DES DR2, Legacy Surveys DR8 photometric redshifts, AllWISE, CatWISE2020, Chandra CSC 2.1, 4XMM-DR13, eRASS1, 2RXS, NVSS, RACS-mid, Milliquas, and in COSMOS the COSMOS2020, Chandra COSMOS Legacy, VLA-COSMOS 3 GHz and zCOSMOS tables; each with a wider cone at the same position as coverage control",
    "Legacy Surveys DR10 catalogue through the public sky viewer for the closest objects, 2026-12-12; frame checked on %d neighbouring galaxies" % FCK.n,
    "Skydex index at commit %s (%s findings): all positions within 30 arcsec, and a topic search for tidal disruption, nuclear transient and changing-look entries" % (IDXC, IDXN)],
    result=("No tidal disruption event candidate, so nothing to compare with the alert streams as a discovery. " + ("The open nuclear transient (RA %.5f, Dec %+.5f) has no counterpart on the TNS mirror, in the ZTF stream, in SIMBAD or NED within 10 arcsec, or on Skydex within 30 arcsec. " % (P9.ra, P9.dec) if PF else "") + "Of the objects above threshold, the TNS mirror has AT 2026akgk, AT 2026amqv, AT 2026amra" + (" and AT 2026amvq (PFAC-SN-R2 on Skydex, by another contributor)" if PF else "") + "; the Rubin stream has objects at the positions of the "
            "COSMOS closest object (flagged bogus there) and of several active nuclei. The first closest object (RA %.5f, Dec %+.5f) is object C of the Skydex finding roman-wfi-transients-hendrik by another contributor, where it is described as nuclear; the measurements here "
            "place it about 0.2 arcsec from the centre of its host's light. Skydex has no tidal disruption entry (topic search: one changing-look quasar entry from Gaia). NOT CHECKED: the Transient Name Server itself (mirror only); catalogues for which the "
            "mirror returned no rows in the control cone, so that absence of a match means nothing: %s; X-ray data deeper than eRASS1 outside COSMOS (none exists in the catalogues queried); NOIRLab Data Lab TAP (connection-pool error, the sky viewer was used instead); "
            "the Legacy Surveys record of %d objects (HTTP 500 from the viewer); SIMBAD for the three pilot leads (HTTP 404 on 2026-12-12).") % (A6.ra, A6.dec, nc_txt, n500))
fm["reported_to"] = "not yet"
# ------------------------------------------------------------------ body
def frow(f):
    r = FS.loc[f]; return "| %s | %s | %s | %s | %.2f | %d / %d | %d / %d | %d / %d | %.2f |" % (NAME[f], filt_dates(f), "{:,}".format(int(r.galaxies_searched)), "%.0f%%" % (100 * r.masked_fraction), r.area_deg2,
        r.tier1_ext_real, r.tier2_ext_real, r.tier1_ext_scramble, r.tier2_ext_scramble, r.tier1_ext_split, r.tier2_ext_split, r.N_expected_baseline)
def erow(f):
    r = FS.loc[f]; fb, fr = L.FIELDS[f]["filts"]; g = lambda k: ("%.2f" % r[k]) if k in r and np.isfinite(r[k]) else "n/a"
    return "| %s | %s | %s | %s | %s / %s / %s / %s | %s | %s |" % (NAME[f], g("eff50_AB"), g("eff80_AB"), g("eff_plateau"), g("eff50_AB_host_lt22p5"), g("eff50_AB_host_22p5_24"), g("eff50_AB_host_24_25"), g("eff50_AB_host_gt25"), g("eff50_tier1_AB") if f != "pfac1084" else "not possible", "%d" % r.n_injected_measured)
def prow(f):
    r = FS.loc[f]; fb, fr = L.FIELDS[f]["filts"]; g = lambda k, s=1.0, p="%.3f": (p % (s * r[k])) if k in r and np.isfinite(r[k]) else "n/a"
    return "| %s | %s; %s | %s / %s / %s | %s / %s / %s | %s; %s | %s / %s | %s / %s |" % (NAME[f], str(r["rel_flux_by_date_" + fb]).replace(";", ", "), str(r["rel_flux_by_date_" + fr]).replace(";", ", "),
        g("scatter_%s_ext_19_20" % fb, 100, "%.1f"), g("scatter_%s_ext_20_21" % fb, 100, "%.1f"), g("scatter_%s_ext_21_22" % fb, 100, "%.1f"), g("scatter_%s_ext_19_20" % fr, 100, "%.1f"), g("scatter_%s_ext_20_21" % fr, 100, "%.1f"), g("scatter_%s_ext_21_22" % fr, 100, "%.1f"),
        g("cross_date_floor_" + fb, 100, "%.2f"), g("cross_date_floor_" + fr, 100, "%.2f"), g("pos_err68_%s_sn12_16" % fb), g("pos_err68_%s_sn_gt40" % fb), g("offhost95_%s_sn12_16" % fb), g("offhost95_%s_sn_gt40" % fb))
agn_n, agn5, non_n, non5 = cnt("agn_ext_n"), cnt("agn_ext_z5"), cnt("nonagn_ext_n"), cnt("nonagn_ext_z5")
cos = FS.loc["cosmos1049"] if "cosmos1049" in FS.index else None
L6 = lum("c1020_6690"); L2 = lum("cosmos1049_23349"); L9 = lum("hltds1062_9197"); L4 = lum("pfac1084_9166") if "pfac1084" in fields else None
vt = AO.assign(cls=np.where(AO.galaxy.astype(bool), "galaxy", "compact")).groupby(["field", "cls"]).size().unstack(fill_value=0)
objtab = "\n".join("| %s | %.5f | %+.5f | %d | %s | %s |" % (r.id, r.ra, r.dec, 3 - r.tier, r.sign, r.verdict) for r in gal.itertuples())
body = f"""## Evidence
This is a null result with a measured sensitivity. Nothing here is a detection of a tidal disruption event, and no object is called a candidate for one.

- **What was looked for.** A star torn apart by a galaxy's central black hole shows up as a new, blue point source exactly at the galaxy's nucleus that brightens over days to weeks and fades over months; ASASSN-19bt, which TESS caught in 2019 while it was still rising, is the model case (Holoien et al. 2019, arXiv:1904.09293). The search asks whether the nucleus of any galaxy in the Roman fields that were visited on more than one date became brighter or fainter by a point source between visits.
- **Data.** {nf} fields of the first public Roman commissioning release with repeat visits in two filters (table below): {"{:,}".format(ngal)} galaxies with a nuclear measurement on at least two dates outside the bright-star masks, {area:.2f} square degrees. The flux inside 0.3 arcsec of each catalogue position is measured on every exposure from the L2 pixels (0.2, 0.4 and 0.6 arcsec as well, and two apertures displaced by 0.6 arcsec); dates are compared pair by pair in each filter.
- **Rules fixed first.** The cuts and the three conditions for a candidate (N: at the nucleus within the positional error from injections; A: no sign of an active nucleus; B: change bluer than an 8000 K blackbody and not reddening) were written to a dated file at 2026-12-12 01:25 UTC, before any individual object outside the star masks had been looked at. The file states what had been seen by then. {nchg} later changes are logged in it with time and reason; all of them came after results were seen. Three change the calibration or the efficiency measurement and no threshold (noise model refit; zero-point surface with a cross-date floor; a corrupted empirical PSF used for injections in two fields). Five make the classification stricter (host must exist in a pre-event catalogue; colour test extended to alert-stream photometry bluer than the Roman filter; single-pixel events; a point-like core already present at the low state; a change shared by the neighbours). One corrects the "moving object" label, which had been given to two X-ray active nuclei. No selection threshold was changed.
- **Real against control.** Galaxy and date-pair combinations above threshold in two filters / in one filter at 7 sigma: {cnt("tier1_ext_real")} / {cnt("tier2_ext_real")} in the real comparisons ({len(gal)} different galaxies), {cnt("tier1_ext_scramble")} / {cnt("tier2_ext_scramble")} when the exposures of two dates are scrambled, {cnt("tier1_ext_split")} / {cnt("tier2_ext_split")} for same-night halves. Brightening and fading are both present ({cnt("tier12_ext_brightening")} and {cnt("tier12_ext_fading")}). Among compact objects the scrambled and split controls do produce objects ({cnt("tier2_scramble")} and {cnt("tier2_split")}, all one-filter, all compact sources of AB {ctl_lo:.1f} to {ctl_hi:.1f}), so one-filter changes of bright compact sources are not trusted; compact objects were never eligible.
- **A calibration finding that mattered.** In the three fields observed in F062 the F062 fluxes of bright compact sources differ between dates by {100 * min(spr_b):.0f} to {100 * max(spr_b):.0f} per cent while the redder filter changes by {100 * min(spr_r):.1f} to {100 * max(spr_r):.1f} per cent (table below; the 0.3 and 0.6 arcsec apertures move together and the concentration does not change, so it is the calibration and not the image quality). In the program 1062 field the offset also varies across each detector. Before this was fitted out with a quadratic zero-point surface per detector and exposure, that field gave {v2n} objects above threshold, {v2up} brightening against {v2dn} fading (table kept in the work directory); after it, {int(FS.loc["hltds1062"].tier1_real + FS.loc["hltds1062"].tier2_real) if "hltds1062" in FS.index else 0}.
- **Injected sources.** 6000 point sources per field, built from the field's own stars, were added to the pixels at galaxy nuclei (within 0.03 arcsec) on one date, scaled by the fitted zero points, and passed through the identical chain. The curves in the plot are the fraction recovered against the magnitude of the injected source.
- **Known objects.** Three transients that are on the Transient Name Server (seen through the Fink mirror) coincide with sample objects and all three are recovered in two filters: AT 2026akgk (COSMOS, z {obj("cosmos1049_89175").z_f062:.0f} in F062), AT 2026amqv and AT 2026amra (program 1062 field, reported by the RAPID team; z {obj("hltds1062_77885").z_f062:.0f} and {obj("hltds1062_80385").z_f062:.0f}). """ + (f"AT 2026amvq in the PFAC field (PFAC-SN-R2 on Skydex) is recovered in F087 at z {A7.z_f087:.0f} and in three F129 pairs. " if PF else "") + f"""Object C of the Skydex finding roman-wfi-transients-hendrik is recovered at z {A6.z_f062:.0f}. Active nuclei: of {"{:,}".format(agn_n)} galaxies with an X-ray, Milliquas or WISE-colour indicator (W1-W2 >= 0.8, Stern et al. 2012), {agn5} ({100 * agn5 / agn_n:.1f}%) change at 5 sigma or more in some comparison, against {non5} of {"{:,}".format(non_n)} ({100 * non5 / non_n:.2f}%) without one.
- **What the {len(gal)} galaxies above threshold are** (`all_objects.csv`, one class each): {kl("agn")} variable nuclei with an active-nucleus indicator or a long-lived point-like core; {kl("nohost")} transients on objects with no pre-event catalogue detection (most of them 24th-magnitude galaxies in the PFAC field, too faint for the ground-based catalogues); {kl("off")} off-centre transients (supernova candidates); {kl("notblue")} nuclear changes that are not blue; {(str(kl("onefilter")) + " nuclear changes seen in one filter with no colour; ") if kl("onefilter") else ""}{kl("known")} known transients; {kl("artefact")} artefacts; {kl("open")} left open (below){"; " + str(kl("other")) + " other" if kl("other") else ""}. The {len(comp)} compact objects are quasars, stars, {n_pix} single-pixel events (in the program 1062 field the two filters share pointings, so a warm pixel repeats in both filters there), AT 2026amqv, and a moving object already published on Skydex (roman-cosmos-distant-object-ct1).
- **The closest objects, and why none is a candidate.**
  1. *{A6.id}* (RA {A6.ra:.5f}, Dec {A6.dec:+.5f}; object C of roman-wfi-transients-hendrik). A point source at a compact galaxy brightened by {A6.D_f062:.0f} +- {A6.eD_f062:.0f} nJy in F062 and {A6.D_f129:.0f} +- {A6.eD_f129:.0f} nJy in F129 in 8 days, colour {A6.colour:+.2f} +- {A6.colour_err:.2f} (bluer than the {A6.blue_threshold:+.2f} threshold), {A6.offset_host_ref:.3f} arcsec from the peak of the earlier image. But the earlier image already contains a point-like core (width {A6.lowstate_core_sigma:.3f} arcsec against {A6.psf_sigma:.3f} for injected point sources), so that peak is the transient itself. {A6.note} Verdict: {A6.verdict}.
  2. *{H9.id}* (RA {H9.ra:.5f}, Dec {H9.dec:+.5f}). A fading of {abs(H9.D_f062):.0f} +- {H9.eD_f062:.0f} nJy in F062 and {abs(H9.D_f129):.0f} +- {H9.eD_f129:.0f} nJy in F129 in 12 days. {H9.note} Verdict: {H9.verdict}.
  3. *{C2.id}* (RA {C2.ra:.5f}, Dec {C2.dec:+.5f}). A new source of {C2.D_f062:.0f} +- {C2.eD_f062:.0f} nJy in F062 on 2026-12-08 at {C2.offset_host_ref:.3f} arcsec from the centre of a small galaxy (limit {C2.offset_limit:.3f}), blue in the Roman filters ({C2.colour:+.2f} +- {C2.colour_err:.2f}). {C2.note} Verdict: {C2.verdict}.
""" + (f"""  4. *{P9.id}* (RA {P9.ra:.5f}, Dec {P9.dec:+.5f}), **the open nuclear transient**. A galaxy of AB {P9.m04:.1f} brightened at its nucleus by {P9.D_approx_blue:.0f} +- {P9.eD_f087:.0f} nJy in F087 (2026-10-14 to 12-06, z {P9.z_f087:.0f}) and by {P9.D_approx_red:.0f} nJy in F129 (2026-10-07 to 12-01). {P9.note} Verdict: {P9.verdict}. It is not a candidate under the pre-set rules because those need a colour from a single pair of dates; with the approximate colour of change [10], which was defined after this object had been seen, it would pass the three conditions as far as they can be tested, and the test for reddening cannot be made.
""" if PF else "") + f"""
| Field | Dates | Galaxies | Masked | deg2 | Real (2 filters / 1) | Scrambled | Same night | Expected events |
|---|---|---|---|---|---|---|---|---|
""" + "\n".join(frow(f) for f in fields) + f"""

## Measured
Efficiency for a point source appearing at a galaxy nucleus, from the injections (magnitudes are those of the new source in the bluer filter of the field):

| Field | 50% | 80% | Plateau | 50% by host nucleus brightness: < 22.5 / 22.5-24 / 24-25 / > 25 | 50%, two filters | Injections measured |
|---|---|---|---|---|---|---|
""" + "\n".join(erow(f) for f in fields) + f"""

Calibration, scatter floor and positional accuracy (bluer filter first):

| Field | Relative flux of bright compact sources by date | Scatter of the change, galaxies AB 19-20 / 20-21 / 21-22, bluer filter (%) | Same, redder filter (%) | Cross-date floor added (%) | Position error of the difference source, 68%, S/N 12-16 / > 40 (arcsec) | Offset from the host peak, 95% of injected nuclear sources (arcsec) |
|---|---|---|---|---|---|---|
""" + "\n".join(prow(f) for f in fields) + f"""

The position of the difference source itself is good to {pe.min():.3f} to {pe.max():.3f} arcsec (68%, by filter and signal-to-noise); what limits the "nuclear" test is where the host's peak is, which is why the last column is ten times larger. Rule N uses, for each object, injections matched in signal-to-noise and host brightness.

Galaxies above threshold (compact objects and all measurements are in `all_objects.csv`):

| Object | RA | Dec | Filters above threshold in one pair of dates | Direction | Verdict |
|---|---|---|---|---|---|
{objtab}

""" + (f"Later leads from our pixel-difference transient search ({len(LDn)} sources it calls nuclear brightenings on galaxies, all in the program 1062 field; `leads_recovery.csv`) were run through the same rules, not added to them: {int((LDn.n_pairs_measured > 0).sum())} are measured here on both dates and {int((LDn.tier_1_or_2 == True).sum())} are above the thresholds of this search ({'; '.join(LDn[LDn.tier_1_or_2 == True].verdict_here.str.split(':').str[0])}); the rest change by less than 5 sigma once the scatter of non-varying galaxies is in the error. None passes.\n\n" if len(LDn) else "") + f"""Three leads handed over from the general transient search were examined first as a pilot and are not part of the counts: one is a red fading source 0.72 arcsec from its galaxy's centre (supernova candidate, a Rubin alert object), one is displaced 0.060 +- 0.008 arcsec from the peak of a compact red galaxy, and one is a fading, reddening transient on a 26th-magnitude dwarf where a nucleus cannot be defined (also a Rubin alert object). Numbers are in the pilot section of `tables_common.txt`.

## Inferred
- **Expected number.** N = area x sum over redshift of the comoving volume element / (1+z) x sum over luminosity of the rest-frame g-band luminosity function of Yao et al. 2023 (arXiv:2303.06523; double power law, their Eq. 16) x sum over peak dates of the detection probability. The detection probability is the injection efficiency at the magnitude of the *change* between the dates, for a blackbody of fixed temperature with a Gaussian rise and exponential decline. Baseline (20,000 K, rise 15 d, decline 30 d rest frame): {nexp:.3f} events in all fields together, of which {float(base.N_z_lt_0p5):.3f} at z < 0.5. Other cases (12,000 and 30,000 K; the fastest and slowest light curves of their sample): {nlo:.3f} to {nhi:.3f}. The calculation assumes a rate per comoving volume constant with redshift and that every host is in the galaxy sample, which makes it an upper bound. The expected number is far below one: this search could not have been expected to find an event, and its null says nothing about the rate.
- **Luminosities of the closest objects** at the catalogue redshift of the host (`luminosity.csv`; flat cosmology, H0 = 70, Omega_m = 0.3). Object 1: photometric redshift {L6.z:.2f} +- {L6.z_err:.2f} from ground-based photometry of an unresolved 23rd-magnitude object, so weak; if right, the 8-day increase alone is nu L_nu = {L6.nuLnu_f062_erg_s:.1e} erg/s at {L6.rest_um_f062:.2f} micron rest (M_AB = {L6.M_AB_f062:.1f}), and the offset of {LG.dN_arcsec:.3f} arcsec is {LG.dN_arcsec * L6.kpc_per_arcsec:.1f} kpc. Object 3: photometric redshift {L2.z:.2f}; nu L_nu = {L2.nuLnu_f062_erg_s:.1e} erg/s at {L2.rest_um_f062:.2f} micron rest (M_AB = {L2.M_AB_f062:.1f}), in the range of a Type Ia supernova near maximum. Object 2: photometric redshift {L9.z:.2f} +- {L9.z_err:.2f} (Legacy Surveys DR8); the change alone is nu L_nu = {L9.nuLnu_f062_erg_s:.1e} erg/s at {L9.rest_um_f062:.2f} micron rest; the luminosity of the source itself is not known because only a change between two dates is measured.""" + (f""" Open nuclear transient (object 4): photometric redshift {L4.z:.2f} +- {L4.z_err:.2f}; the F087 change is nu L_nu = {L4.nuLnu_f087_erg_s:.1e} erg/s at {L4.rest_um_f087:.2f} micron rest (M_AB = {L4.M_AB_f087:.1f}) and was still rising at the last date; the approximate colour corresponds to a blackbody of {L4.T_rest_K_red_end / 1000:.0f},000 to {L4.T_rest_K_blue_end / 1000:.0f},000 K in the rest frame (68% range of the redder version of the colour), and is {L4.sigma_bluer_than_nu_one_third:.1f} sigma bluer than F_nu ~ nu^(1/3). A tidal disruption event, a supernova near maximum and a flare of a weak active nucleus all fit these numbers.""" if PF else "") + f"""

## Confidence
- That no object passes the three conditions: this is a count under written rules, with every object above threshold listed. Judgment enters in two verdicts that were set by hand from stated measurements (objects 1 and 2 above) and in the five classification rules added after seeing results; all five make it harder to pass, so they cannot have removed a candidate that the original rules would have accepted, except in one way: object 1 passed the original N, A and B and was rejected by the later "point-like core already present" rule together with the offset of its host's light. A reader who rejects that rule should treat object 1 as an open nuclear-transient candidate that is already on Skydex under another contributor's name.""" + ("""
- The open nuclear transient (object 4): that the nucleus brightened is measured (five late exposures on five detector positions, two filters, neighbours unchanged). That it is blue rests on filters taken 5 to 7 days apart. What it is cannot be decided with these data, and the frozen rules make no claim for it; the label it carries was written after it had been seen.""" if PF else "") + f"""
- That the controls are clean for galaxies: computed (zero scrambled and zero same-night objects among galaxies in every field).
- Efficiency: computed from injections, but with a PSF that ignores variation across the field, and only for sources within 0.03 arcsec of the catalogue position. In the program 1062 field the plateau is {FS.loc["hltds1062"].eff_plateau if "hltds1062" in FS.index else float("nan"):.2f} rather than 1 because a tenth of the objects sit on a single pixel set with a flagged pixel.
- Expected number: an order-of-magnitude statement. The luminosity function is extrapolated from z < 0.5 to the redshifts Roman reaches, and the spectrum is a single blackbody.

## Left out
- Galaxies inside the bright-star masks ({", ".join("%.0f%%" % (100 * FS.loc[f, "masked_fraction"]) for f in fields)} of the sample objects in the {nf} fields).
- Compact objects: measured and listed, never eligible, because a quasar or star cannot be told from a compact host with these data.
- Changes of an extended kind (failing the point-source concentration test) and one-filter changes below 7 sigma.
- Other fields of the release with repeat visits (the programs 1009/1093 standard field, the program 1089 field, the north ecliptic pole programs, and the star-dominated or grism fields) were not searched here. No statement is made about them.
""" + ("- In the PFAC field the two filters were never taken on the same pair of dates, so only one-filter detections were possible there.\n" if "pfac1084" in fields else "") + f"""
## Open questions
- Object 1: a spectrum would give the redshift and the type; a later Roman or ground-based image after it fades would show where the host's centre is.
""" + ("- Object 4 (open nuclear transient): later epochs in two filters on the same date would show whether it stays blue as it evolves (tidal disruption event), reddens within weeks (supernova) or flickers (active nucleus); a spectrum of the host would give the redshift and show any emission lines.\n" if PF else "") + f"""- Object 2: a third epoch would say whether the fading continues and reddens (supernova) or flickers (active nucleus); an X-ray or radio observation of the host would test for an active nucleus, which no existing catalogue can do at that position.
- The F062 calibration differences between dates are handled empirically here; an official flat-field or zero-point update would remove the largest systematic.

## Reproduce
`run_all.sh` lists the commands in order; the code reads the public bucket anonymously. Rules: `RULES_tde_2026-12-12.txt`. Per-field numbers: `fields_summary.csv`. Objects: `all_objects.csv`. The index of Skydex used for the duplicate check is commit {IDXC}.

## Corrections
None yet.
"""
open("%s/%s.md" % (O, ID), "w").write("---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=120) + "---\n\n" + body)
# ------------------------------------------------------------------ tables: main ones copied, minor ones bundled
for a, b in ((W + "/RULES_tde_2026-12-12.txt", None), (W + "/RULES_tde_2026-12-12.json", None), (W + "/literature.txt", None), (W + "/summary/fields_summary.csv", None), (W + "/summary/all_objects.csv", None), (W + "/expected/expected.csv", None),
             (W + "/expected/expected.txt", None), (W + "/luminosity.csv", None), (W + "/summary/known_recovery.csv", None), (W + "/summary/leads_recovery.csv", None)): shutil.copy(a, O + "/" + os.path.basename(a))
def bundle(name, paths):
    with open(O + "/" + name, "w") as o:
        for p in paths:
            if os.path.exists(p): o.write("### %s\n" % p.replace(W + "/", "")); o.write(open(p).read().rstrip("\n") + "\n\n")
    return os.path.getsize(O + "/" + name)
sizes = {"tables_common.txt": bundle("tables_common.txt", [W + "/programs.csv", W + "/host_redshifts.csv", W + "/pilot/pilot_summary.txt", W + "/pilot/leads.csv", W + "/skydex/index_version.txt", W + "/skydex/matches_30arcsec.csv", W + "/skydex/topic_matches.csv"])}
for f in fields:
    D = L.field_dir(f); a = [D + "/" + k for k in ("epochs.csv", "cutflow.csv", "cutflow_inj.csv", "eff_summary.txt", "eff_filter.csv", "eff_object.csv", "epsf_check.csv", "noise_model.json", "floor.csv", "psfcheck.csv", "position_accuracy.csv", "agn_recovery.csv",
                                                "fieldcats_status.csv", "local_check.csv", "nuclear_cand.csv", "cand_lightcurves.csv", "pfac_colour.csv", "notes.csv", "classification.txt")]
    a += sorted(glob.glob(D + "/ext/legacy_dr10*.csv") + glob.glob(D + "/ext/frame_check*summary.csv") + glob.glob(D + "/ext/frame_check_gal_legacy_dr10.csv") + glob.glob(D + "/ext/rubin_nightly_*.csv") + glob.glob(D + "/hostresidual_*.csv")) + [L.WORK + "/known/known_%s.csv" % f]
    sizes["tables_%s.txt" % f] = bundle("tables_%s.txt" % f, a); sizes["external_%s.txt" % f] = bundle("external_%s.txt" % f, [D + "/geom_cand.csv", D + "/ext/brokers.csv", D + "/ext/external_summary.csv"])
assert max(sizes.values()) < 500000, sizes
print("wrote", O, "; short_description", len(short), "chars; bundles", sizes, "; md", os.path.getsize("%s/%s.md" % (O, ID)), "bytes")
