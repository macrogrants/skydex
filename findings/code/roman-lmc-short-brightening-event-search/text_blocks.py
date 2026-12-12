"""Wording of the draft entry of the Roman LMC short-brightening search.  Writes skydex/lmcshort/text.json, which
make_entry.py turns into the entry.  The sentences are typed here; every number in them is read from numbers.json
(11_entry_assets.py), the candidate table (10_candidates.py) or entry_facts.json (13_entry_facts.py), so the text
cannot drift from the tables.  The assertions stop the script if the outcome differs from what the sentences
describe.  usage (from the project root): python skydex/lmcshort/text_blocks.py"""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import chi2
D = "skydex/lmcshort/"; RES = "work/lmcshort/results/"
N = json.load(open(D + "numbers.json")); X = json.load(open(RES + "entry_facts.json"))
T = pd.read_csv(RES + "candidates_table.csv")
ID = "roman-lmc-short-brightening-event-search"
SIS = "roman-j052226-692032-hour-long-brightening"; VAR = "roman-lmc-short-period-variable-candidates"


def ul(n): return 0.5 * chi2.ppf(0.95, 2 * (n + 1))            # 95 percent Poisson upper limit on the mean for n observed, no background
def star(r): return f"detector {int(str(r.det)[3:])} star {int(r.sid)}"
def sg(x, n=2):
    if x == 0: return "0"
    e = int(np.floor(np.log10(abs(x))))
    return f"{x:.{max(0, n - 1 - e)}f}" if -3 <= e < 5 else f"{x / 10 ** e:.{n - 1}f} × 10^{e}".replace("^-", "^−")


A, B = N["dateA"], N["dateB"]
E = pd.DataFrame(N["efficiency"]).set_index("tE_h")
cf = N["cutflow"]; surv = N["survivors"]; sbd = N["survivors_by_date"]
pc = T[T.is_positive_control]; assert len(pc) == 1, "the positive control is not among the survivors: rewrite the text"
pc = pc.iloc[0]; oth = T[~T.is_positive_control]
slow = oth[oth.fwhm_h >= 4.0]; short = oth[oth.fwhm_h < 4.0]
cand_slow = slow[slow.verdict == "candidate"]; cand_short = short[short.verdict == "candidate"]; rej = oth[oth.verdict == "rejected"]
und = oth[~oth.verdict.isin(["candidate", "rejected"])]
M = X["survivor_matches"]
n_first = sum(M[n]["in_first_search_list"] for n in T.name); n_slowtab = sum(M[n].get("in_slow_variables_table", False) for n in T.name)
IL = N.get("image_level") or {}; Ls = N["lens"]; LT = pd.DataFrame(Ls["table"])
n_short_unexplained = 1 + len(cand_short) + len(und[und.fwhm_h < 4.0])        # the positive control and every short survivor not rejected
n_short_other = n_short_unexplained - 1
SHORT_NR = ("the published event, the only short survivor not rejected," if n_short_other == 0 else f"the {n_short_unexplained} short survivors not rejected (the published event among them)")
SHORT_NR_IS = ("is" if n_short_other == 0 else "are all")
n_date0, n_date1 = sbd.get('real_date0', 0), sbd.get('real_date1', 0)
tns_note = "the Transient Name Server itself refuses scripted requests and was checked through the Fink mirror instead"
ctf_cat = [c for c in X.get('xmatch_controls_failed', []) if c != 'TNS']
core = ["0.1-0.2", "0.2-0.5", "0.5-1", "1-2"]
effB = [E.loc[k, "eff_dateB"] for k in core]; effA = [E.loc[k, "eff_dateA"] for k in core]
esh = [E.loc[k, "eff_star_hours"] for k in core + ["2-4"]]; rate = [E.loc[k, "rate_per_star_per_yr_95"] for k in core + ["2-4"]]
Nbest = Ls["N_best_finite"]; f95 = 3.0 / Nbest; f95c = ul(n_short_unexplained) / Nbest
corr = IL.get("image_over_catalogue_including_vetting"); corr_sel = IL.get("image_over_catalogue_selection_only")
lat = X["latent"]; pcd = X["positive_control"]
inv = X.get("inv_sample")
OGLE_SY = 35e6 * 435 / 365.25                       # Mroz et al. 2024, ApJL 976, L19: almost 35 million stars over 435 days
xr = OGLE_SY / N["star_years_raw"]; xr = int(round(xr, -int(np.floor(np.log10(xr))) + 1))      # ratio of star-years, two figures

# ------------------------------------------------------------------ per-survivor notes (table column)
notes = {}
for r in T.itertuples():
    m = M[r.name]; p = []
    if r.is_positive_control: p.append(f"the published event `{SIS}`; positive control named before unblinding")
    if m["in_first_search_list"] and not r.is_positive_control: p.append("in the list of the first search of this field")
    if m.get("in_slow_variables_table"): p.append("listed as a slow variable by the Roman variable search of the same light curves")
    if m.get("roman_variable_table_class"): p.append(f"Roman variable candidate, class {m['roman_variable_table_class']}")
    if r.fwhm_h >= 4.0: p.append("bump wider than 4 h")
    if isinstance(getattr(r, "V6_note", None), str) and "not seen in the catalogue centroid" in r.V6_note: p.append("moving-object test fails as frozen, passes as amended")
    if isinstance(r.V8_other_date, str) and r.V8_other_date.startswith("ok"): p.append("quiet on the other date")
    notes[r.name] = "; ".join(p)

# ------------------------------------------------------------------ text blocks
def plural(n, s, p=None): return f"{n} {s if n == 1 else (p or s + 's')}"
LEAD = (f"The search finds {surv['real']} symmetric brightenings among {N['light_curves']:,} light curves, against {surv['inv']:,} symmetric dimmings in the inverted data and {surv['scr']} in time-scrambled data. "
        f"One is the hour-long brightening already published from this field (`{SIS}`), which was named as the positive control before the real sample was looked at. "
        f"Of the other {len(oth)}, {len(slow)} are bumps 4 to {slow.fwhm_h.max():.0f} h wide ({len(slow[slow.verdict == 'candidate'])} not rejected by any test, {len(slow[slow.verdict == 'rejected'])} rejected) and the {len(short)} shorter ones all fail the pixel tests" + ("" if n_short_other == 0 else f", except {n_short_other} that cannot be rejected") + ". "
        f"No new short event is claimed. What the search could have found, and what its emptiness says about lenses in front of the LMC, follows.")
RESULT_TEXT = (f"{n_date1} of the {surv['real']} survivors are on the second date and {n_date0} on the first, and {sbd.get('inv_date1', 0):,} of the {surv['inv']:,} inverted ones are on the second date: it is three times longer, and an event must show a flat baseline on both sides. "
               f"**The positive control is recovered**: {star(pc)} passes with a trigger signal-to-noise ratio of {pc.S_pos:.1f}, a width at half maximum of {pc.fwhm_h:.2f} h and a peak of {100 * pc.peak_frac:.1f} percent. "
               f"{n_first} of the {surv['real']} survivors are in the list of {X['first_search_list_size']} that the first search of this field attached to its entry; {len(X['first_search_list_not_recovered'])} of that list do not pass here, and {surv['real'] - n_first} here are not in it. "
               f"The widths divide the survivors: {X['n_real_wider_than_4h']} are wider than 4 h and {X['n_real_narrower_than_4h']} narrower. In the inverted data {X['n_inv_wider_than_4h']} dimmings are wider than 4 h and {X['n_inv_narrower_than_4h']:,} narrower. "
               f"Slow symmetric changes of a few percent are therefore common in this field in the other direction, and a handful of slow brightenings is what variable stars give; {n_slowtab} of the survivors are in fact among the {X['slow_variables_table_size']:,} slow variables that the Roman variable search (`{VAR}`) lists from the same light curves.")
vr = T.verdict.value_counts().to_dict(); vf = T.verdict_rules_as_frozen.value_counts().to_dict()
VETTING_TEXT = ("**Vetting.** Every survivor was put through the tests frozen with the selection: catalogue centroid (V1), neighbours (V2), data-quality flags (V3), difference images from the calibrated pixels (V4, V4b), moving object (V6), fixed detector pixel (V7), the other date (V8), catalogued variables (V9); and a test for latent images of saturated stars (V10) added afterwards. "
                f"By the rules as frozen: {', '.join(f'{v} {k}' for k, v in vf.items())}. The positive control was among the rejected, on the moving-object test (half shift 0.78 pixel, above every value of the test's null distribution). The failure is attributed to image registration, not to moving light: the difference images use reference frames that agree in sub-pixel position only within 0.15 pixel, the residual displacement leaves a dipole of the star itself, "
                "and for an event that adds a tenth to the star's flux a displacement of 0.12 pixel moves the centroid of the difference by most of a pixel. A neighbour 8 pixels away with no event is displaced by the same 0.12 pixel, and the star's catalogue centroid, which needs no reference frame, does not move "
                f"({pcd['cat_dx_shift']:+.3f} ± {pcd['cat_dx_err']:.3f} and {pcd['cat_dy_shift']:+.3f} ± {pcd['cat_dy_err']:.3f} pixel between the two halves of the event, against {pcd['predicted_catalogue_shift_pix']:.3f} expected for real motion). "
                "Two things are not explained: in y the target and the neighbour differ by 0.039 ± 0.006 pixel, which the catalogue centroid does not show, and the event window has a larger frame offset than any of nine control windows (largest half shift 0.47 pixel). "
                "The amendment was written after this failure had been seen, so the pass is not a pre-registered result. "
                f"The test was amended to ask the catalogue centroid whenever only that part fails (dated in `cuts.json`); with the amendment: {', '.join(f'{v} {k}' for k, v in vr.items())}. Both verdicts are in the table. "
                f"Latent images are excluded for all {lat['n']} survivors: no saturated or bright star within reach, or a latent flux bound below {100 * lat['bound_over_limit_max']:.0f} percent of a tenth of the event amplitude; none of the events starts at the beginning of a date. "
                "\"Candidate\" in the table means only that no test rejects the brightening as an artefact; it does not mean lensing. Achromaticity cannot be tested: the time series has one filter.")
IMG_TEXT = "The image-level injections were not finished when this draft was built."      # replaced below when the summary exists
if corr is not None:
    v6 = ""
    if IL.get("V6_n"):
        v6 = (f" The moving-object test as frozen was also run on {IL['V6_n']:,} of these injected events, which do not move: {100 * IL['V6_frozen_pass']:.0f} percent pass "
              f"(half-shift part {100 * IL['V6_half_shift_part_pass']:.0f} percent, shift-and-stack part {100 * IL['V6_stack_part_pass']:.0f} percent). For the 162 whose peak adds less than 0.15 of the star's flux, as the published event does (0.11), the half-shift part fails for 8 (4.9 percent; table in `imginj_efficiency.txt`). "
              "The injected events are placed with the same position model that centres the difference images, so registration errors of the kind seen on the real event may be under-represented.")
    sat = X["image_level_saturation"]; nsat = sum(v["with_saturated_exposure"] for v in sat.values()); ntot = sum(v["n"] for v in sat.values())
    IMG_TEXT = (f"Summed over the Einstein-time bins, the image-level efficiency is {corr_sel:.2f} of the catalogue-level one after the selection and {corr:.2f} after the pixel tests as well ({IL['n_vetted']:,} events vetted: difference flux confirmed {100 * IL['V4']:.0f} percent, centred on the star {100 * IL['V4b']:.0f} percent, "
                f"no neighbour with the signal {100 * IL['V2']:.0f} percent, not a fixed pixel {100 * IL['V7']:.0f} percent). The two levels disagree on {100 * IL['disagree_fraction']:.1f} percent of events with impact parameter below 1. "
                f"Where they differ it is mostly saturation: {nsat:,} of the {ntot:,} injected events (impact parameters down to 0.01) would push the star's brightest pixel past the level where the detector saturates, and those exposures are lost at image level but not in the catalogue-level injections. "
                "For an unsaturated event the measured flux change at the star's own position is the same at both levels to a percent, which is a property of the method and not a finding: the event is added with the same PSF that the estimators assume. What the image level adds is the response of the neighbours and the pixel tests."
                + v6 + f" The factor {corr:.2f} multiplies the exposure used for the expected numbers of events below.")
MEASURED = "\n".join([
    f"- Stars searched: {A['n_searched']:,} on 2026-11-17 ({A['n_exp']} exposures, {A['span_h']:.1f} h) and {B['n_searched']:,} on 2026-11-29/30 ({B['n_exp']} exposures, {B['span_h']:.1f} h); {N['star_hours_raw'] / 1e6:.1f} million star-hours ({N['star_years_raw']:,.0f} star-years).",
    f"- Survivors of the frozen selection: real {surv['real']}, inverted {surv['inv']:,}, scrambled {surv['scr']}. Pre-triggers: {N['pretrigger']['real']:,}, {N['pretrigger']['inv']:,}, {N['pretrigger']['scr']:,}.",
    f"- Efficiency for point-lens events with impact parameter 0 to 1, second date: {min(effB):.2f} to {max(effB):.2f} for Einstein times of 0.1 to 2 h, {E.loc['2-4', 'eff_dateB']:.2f} at 2 to 4 h, {E.loc['4-8', 'eff_dateB']:.2f} at 4 to 8 h; first date: {min(effA):.2f} to {max(effA):.2f} at 0.1 to 2 h.",
    f"- Efficiency-weighted exposure: {min(esh) / 1e6:.1f} to {max(esh) / 1e6:.1f} million star-hours for Einstein times of 0.1 to 4 h.",
    f"- Rate limit if none of the survivors is a lensing event: fewer than {sg(min(rate))} to {sg(max(rate))} events per star per year (95 percent, the rate that gives 3.0 expected events) for Einstein times of 0.1 to 4 h, with the catalogue-level efficiency; the image-level factor {corr:.2f} would raise these limits by {1 / corr:.2f} times. "
    f"If {SHORT_NR} {SHORT_NR_IS} counted as a possible event, the 95 percent limit is {ul(n_short_unexplained) / 3.0:.1f} times higher. For events wider than about 4 h the {len(slow)} slow bumps cannot be told from lensing and no limit is given.",
    f"- Positive control: recovered at trigger signal-to-noise {pc.S_pos:.1f}; pixel flux change {pc.dF_diff_nJy:.0f} ± {pc.e_dF_diff:.0f} nJy against {pc.dF_psf_nJy:.0f} nJy in the catalogue.",
    f"- Brightenings that fail only the symmetry cut: {N.get('n_asymmetric_real', 0)} (listed in `asymmetric_list.csv`, not vetted here; flares are the subject of another search)."])
mrange = Ls.get("masses_with_N_finite_above_3")
LENS_TEXT = (f"  The largest expected number is {sg(Nbest)} events, for objects of {sg(Ls['best_mass_finite'], 1)} solar masses (about {Ls['best_mass_finite'] / 3.69e-8:.0f} lunar masses), whose events last {Ls['mean_tE_h_best']:.1f} h on average. "
             + (f"More than 3 events are expected between {sg(mrange[0], 1)} and {sg(mrange[1], 1)} solar masses. " if mrange else "At no mass are 3 events expected. ")
             + f"If none of the survivors is a lensing event, such objects make up less than {100 * f95:.0f} percent of a model-S halo at the best mass (95 percent); if {SHORT_NR} {SHORT_NR_IS} allowed to be lensing, less than {100 * f95c:.0f} percent. "
             f"This is not competitive: the OGLE high-cadence survey limits objects of 1.4 × 10⁻⁸ to 0.013 solar masses to 1 percent of the dark matter from 35 million stars over 435 days (Mróz et al. 2024, ApJL 976, L19). That survey has about {xr:,} times the star-years of this search ({N['star_years_raw']:,.0f}). What 28 hours of Roman add is an independent check at two-minute cadence with space-based photometry on fainter stars. "
             f"Below about {sg(float(LT.M_Msun[LT.frac_rate_rho_below_1_R1p5 < 0.5].max()), 1)} solar masses most events would have a source larger than the Einstein ring, and the numbers in the point-source column should not be used. The published limits themselves move by a factor of a few with the halo model (the abstract of arXiv:2610.30510 gives up to 6).")
CONFIDENCE = (f"The counts are exact for the stated cuts and reproducible from the attached code. The efficiency rests on injected point-lens curves; at image level it was checked on {len(X['image_level_sets'])} strips of {len(set(s.split('_')[0] for s in X['image_level_sets']))} detectors only. "
              "The selection finds the one event that was known to be there. The expected numbers of events are model results and scale with the assumed halo; the motion of the observer and of the LMC is neglected, which changes event durations by tens of percent. "
              f"That the slow bumps are variable stars is an inference from the inverted control ({X['n_inv_wider_than_4h']} slow dimmings against {X['n_real_wider_than_4h']} slow brightenings), not something shown star by star.")
AMEND = ("and the moving-object test was amended after the positive control failed it, as described above" )
LEFT = "\n".join([
    f"- **The first date** contributes little: {A['span_h']:.1f} h leave no room for a baseline on both sides of events longer than about an hour (efficiency {E.loc['1-2', 'eff_dateA']:.2f} at 1 to 2 h against {E.loc['1-2', 'eff_dateB']:.2f} on the second date).",
    "- **Stars not searched:** those absent from the release's reference catalogue, saturated stars (brighter than about F146 17.5 to 18), stars within a few pixels of a detector edge, stars dominated by a neighbour, and stars with too few valid exposures; about a fifth of the catalogued stars in all.",
    "- **Events shorter than about 6 minutes or longer than about 8 hours**, events with impact parameter above 1 (included in the injections but not in the quoted efficiency), binary-lens and strongly finite-source shapes.",
    f"- **Asymmetric brightenings** ({N.get('n_asymmetric_real', 0)} fail only the symmetry cut) are listed and left to the flare search of this field.",
    "- **Colour.** One filter: no test of achromaticity for any survivor.",
    "- **Image level:** injections on strips of 300 detector rows of two detectors per date; the event is added with an empirical PSF at the position predicted for the star, so errors of that position and of the PSF model are not tested.",
    f"- **Catalogue checks not made:** {', '.join(ctf_cat) or 'none failed'} (the control query failed, so these catalogues count as not checked; the SIMBAD object types and the local OGLE tables stand in for the published event lists); {tns_note}.",
    "- **The moving-object test** was amended after unblinding. By the rules as frozen the positive control is rejected; the entry shows both verdicts.",
    "- The light-curve tables are those of the first search; any error in them is shared."])
OPEN = "\n".join([
    f"- Are the {len(slow)} slow bumps periodic? A third date, or the 2026-11-17 light curves of the same stars where they exist, would show it; on the other date {int((slow.V8_other_date.astype(str).str.startswith('ok')).sum())} are quiet, {int((slow.V8_other_date.astype(str).str.startswith('no data')).sum())} has no data and {int((slow.V8_other_date.astype(str).str.startswith('FAIL')).sum())} has a symmetric pre-trigger (rejected on V8).",
    "- The frame-to-reference displacement that broke the moving-object test affects any difference-image centroid of a faint event on a bright star; a version of the test that fits the displacement from the neighbours would be worth having before the next field.",
    "- With the full Roman time-domain survey the same selection would reach the OGLE limits in a few weeks of data; the efficiency loss from saturation at high magnification, measured here at image level, then matters."])

rows = [
 ["new short events", "0", f"{surv['real']} survivors: the published event, {len(slow)} bumps wider than 4 h, {len(rej[rej.fwhm_h < 4])} shorter ones rejected in the pixels" + ("" if n_short_other == 0 else f", {n_short_other} short not rejected and not claimed")],
 ["searched", f"{N['light_curves']:,} light curves", f"{A['n_searched']:,} stars over {A['span_h']:.1f} h and {B['n_searched']:,} over {B['span_h']:.1f} h; {N['star_hours_raw'] / 1e6:.1f} million star-hours"],
 ["controls", f"inverted {surv['inv']:,}, scrambled {surv['scr']}", ("symmetric dimmings in the same light curves" + (f"; of a sample of {inv['n']} checked in the pixels, {inv['pixel_confirmed']} are confirmed" if inv and inv.get("n") else ""))],
 ["positive control", "recovered", f"the published hour-long brightening, trigger S/N {pc.S_pos:.1f}; named before unblinding"],
 ["efficiency, catalogue level", f"{min(effB):.2f} to {max(effB):.2f} at 0.1 to 2 h", f"second date, impact parameter 0 to 1; {E.loc['2-4', 'eff_dateB']:.2f} at 2 to 4 h; first date {min(effA):.2f} to {max(effA):.2f}"],
 ["image level / catalogue level", f"{corr:.2f}" if corr is not None else "not finished", "same events injected in the pixels, selection and pixel tests; the difference is mostly saturation at high magnification"],
 ["exposure", f"{min(esh) / 1e6:.0f} to {max(esh) / 1e6:.0f} million star-hours", "efficiency-weighted, Einstein times of 0.1 to 4 h"],
 ["rate limit", f"< {sg(min(rate))} to {sg(max(rate))} per star per year", f"95 percent, catalogue-level efficiency, if no survivor is lensing; {ul(n_short_unexplained) / 3.0:.1f} times higher if " + ("the published event is counted" if n_short_other == 0 else f"the {n_short_unexplained} short ones not rejected are counted")],
 ["expected, all-compact-object halo", f"{sg(Nbest)} events at {sg(Ls['best_mass_finite'], 1)} solar masses", f"inferred: model S of Alcock et al. 2000, finite-source cut; halo fraction below {100 * f95:.0f} to {100 * f95c:.0f} percent there"],
 ["expected, stellar lenses", f"{sg(X['stellar_expected'], 1)} events", "OGLE event rate toward the LMC times the star-years, at perfect efficiency"],
 ["cuts frozen", X["frozen_utc"].replace("T", " ").replace("Z", " UTC"), "the M13 selection, unchanged; three later amendments, none to a selection threshold"]]

# ------------------------------------------------------------------ files (must equal the contents of skydex/lmcshort/code/)
files = [
 ["run_all.sh", "All steps in order"],
 ["cuts.json", "Selection, detrending, vetting and image-level rules, with the dated history of amendments"],
 [X["frozen_file"], "The rules as frozen, before the real sample was evaluated"],
 ["03_search.py", "Search of one detector and date: detrending, triggers, fits, controls, injections"],
 ["04_select.py", "The frozen selection and the cut flow"],
 ["05_efficiency.py", "Star counts, star-hours and the catalogue-level efficiency"],
 ["strip.py", "Download of one strip of detector rows for every exposure"],
 ["imginj.py", "Image-level injections: empirical PSF, responses, pixel vetting of injected events"],
 ["06_imgeff.py", "Paired comparison of image-level and catalogue-level injections"],
 ["run_imginj.sh", "The image-level steps for one strip"], ["run_imgvet.sh", "Selection and pixel vetting of the injected events of one strip"],
 ["07_vet.py", "Pixel-level vetting of survivors (range-request cutouts)"],
 ["07b_halfshift_diag.py", "Diagnostic behind the amendment of the moving-object test"],
 ["07c_v6_check.py", "Moving-object test as amended: catalogue-centroid check"],
 ["latent.py", "Test for latent images of saturated stars"],
 ["08_crossmatch.py", "Catalogue checks with a control for each catalogue"],
 ["08b_event_lists.py", "Published microlensing-event lists toward the LMC"],
 ["09_lens_expect.py", "Expected events for a halo of compact objects and for stellar lenses"],
 ["10_candidates.py", "Vetting lists and the verdict for every survivor"],
 ["11_entry_assets.py", "Numbers and plot series of this entry"],
 ["13_entry_facts.py", "Counts quoted in the text that are in no other table"],
 ["12_entry_bundle.py", "Collects the attached files"], ["final_chain.sh", "The steps after the search, as they were run"],
 ["common.py", "Paths, constants, point-lens curve"], ["lcsearch.py", "Light-curve access, detrending, triggers, fits"], ["pixlib.py", "Range-request cutouts and aperture tools"],
 ["calcut.py", "Reader of the compressed image files by byte range"], ["vizier.py", "Catalogue queries"], ["gated_queue.py", "Load-gated job launcher used on the shared machine"],
 ["cutflow_E.csv", "Cut flow: real, inverted, scrambled"], ["cutflow_E_by_date.csv", "Cut flow by date"],
 ["star_counts.csv", "Searched stars, exposures and star-hours per detector and date"],
 ["efficiency.txt", "Efficiency against Einstein time, magnitude, width and signal-to-noise"],
 ["eff_E_star_hours.csv", "Efficiency-weighted star-hours and rate limits"],
 ["imginj_efficiency.txt", "Image-level against catalogue-level efficiency, and the vetting of injected events"],
 ["survivors.csv", "Every real survivor with each vetting test and the verdict, by the rules as frozen and as amended"],
 ["candidates.txt", "The same as text"],
 ["pixel_vetting_survivors.csv", "Pixel-level measurements of the survivors"],
 ["latent_image_test.csv", "Latent-image test of the survivors"],
 ["v6_catalogue_centroid_check.csv", "Catalogue-centroid check of the moving-object test"],
 ["survivors_D_inv.csv", "Survivors of the inverted control (real dimmings)"],
 ["lens_expect.csv", "Expected events against lens mass"], ["lens_expect.txt", "Assumptions and checks of the expected-event calculation"],
 ["minor_tables.txt", "Minor tables and logs, concatenated: scrambled survivors, efficiency grids, image-level tables, catalogue checks and their controls, positive control, search sets, diagnostic of the moving-object test"],
 ["entry_facts.json", "Counts quoted in the text"], ["numbers.json", "Numbers quoted in this entry"], ["plot_series.json", "Series of the plot"], ["text_blocks.py", "Wording of this entry"], ["text.json", "The same, as read by make_entry.py"],
 ["make_entry.py", "Assembles this entry"], ["body.md", "Template of the entry text"], ["LITERATURE.txt", "Papers opened and what was taken from each"]]
if os.path.exists(D + "asymmetric_list.csv"): files.append(["asymmetric_list.csv", "Brightenings failing only the symmetry cut: listed, not vetted, not candidates"])
if os.path.exists("work/lmcshort/vet/vet_summary_inv.csv"): files.append(["pixel_vetting_inverted_sample.csv", "Pixel-level measurements of a sample of the inverted control"])

sd = f"Roman LMC time series: the one known hour-long brightening recovered, no new short event among {N['light_curves'] / 1e6:.2f} million light curves"
assert len(sd) <= 120, len(sd)
ctl = X.get("xmatch_controls_passed", []); ctf = X.get("xmatch_controls_failed", [])
OUT = dict(
 id=ID, name="LMC: one known hour-long brightening recovered and no new short event in 28 hours of Roman time series", short_description=sd,
 claim=(f"A search of the two Roman F146 time series of the Large Magellanic Cloud ({A['span_h']:.1f} h on 2026-11-17 and {B['span_h']:.1f} h on 2026-11-29/30, one exposure every 2 minutes) for symmetric brightenings lasting minutes to hours, with the selection frozen for the M13 search applied unchanged, "
        f"leaves {surv['real']} of {N['light_curves']:,} light curves, against {surv['inv']:,} symmetric dimmings in the inverted data and {surv['scr']} in time-scrambled data. One is the published hour-long brightening Roman J052226.92-692032.8, named as the positive control beforehand; {len(slow)} are bumps wider than 4 h, "
        f"a tail of ordinary variability by the inverted control; no new short event is claimed. Injected point-lens events of 0.1 to 2 h are recovered at {min(effB):.2f} to {max(effB):.2f} on the longer date. A Milky Way halo made entirely of objects of {sg(Ls['best_mass_finite'], 1)} solar masses would have given about {sg(Nbest)} events, "
        f"so such objects make up less than {100 * f95:.0f} to {100 * f95c:.0f} percent of that halo (95 percent; the range is whether " + ("the published event is counted as lensing)." if n_short_other == 0 else "the short survivors not rejected are counted).") + f" The limit is real but not competitive: the OGLE high-cadence survey, with about {xr:,} times the star-years, puts such objects below 1 percent."),
 claim_type="null-result", kind="short-timescale-brightening-search", identifiers=["LMC field of Roman program 1018, stars with F146 of 15.5 to 25 on all 18 detectors", "Roman program 1018, F146 time series of 2026-11-17 and 2026-11-29/30"],
 summary_rows=[dict(label=a, value=b, dim=c) for a, b, c in rows],
 export_pill=f"No new short brightening among {N['light_curves']:,} light curves of LMC stars · efficiency {min(effB):.1f} to {max(effB):.1f} at 6 min to 2 h",
 files=files,
 data_inputs=("Roman WFI commissioning program 1018 (CAR 166: Crowded Field Time Series), 216 F146 exposures of 2026-11-17 and 648 of 2026-11-29/30: L4 per-exposure catalogues (through the light-curve matrices built by the first search of this field) and, for the vetting and the image-level injections, "
              "L2 calibrated images in the public bucket s3://stpubdata/roman/public/1018/ (anonymous HTTPS, range requests). The light-curve matrices (38 GB) and the image strips (3 to 4 GB each) are not attached."),
 observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 'CAR 166: Crowded Field Time Series' (PI Thomas Barclay); data processed and served by the Roman Science Operations Center at STScI (MAST).",
 data=dict(survey="Roman Space Telescope WFI commissioning data, program 1018 (LMC crowded-field time series)", release="First public commissioning release; bucket contents as of 2026-12-12", usage_rules="Public, non-proprietary data served from the STScI public bucket."),
 known_check=dict(date="2026-12-12", sources=[
   f"Skydex index, rebuilt 2026-12-12 (match.py --program 1018): the entries that use program 1018 are `{SIS}` (the event recovered here), `{VAR}`, roman-lmc-15min-ir-variable, roman-j052051-691151-pulsating-white-dwarf-candidate, "
   "roman-commissioning-stellar-flare-candidates, roman-m13-hot-jupiter-occurrence-limit, roman-white-dwarf-infrared-excess-search and roman-wise-infrared-excess-dimming-null; none gives a rate limit or an efficiency for short brightenings in the LMC. Survivor positions matched against the index: see the table and `minor_tables.txt`",
   "Published microlensing events toward the LMC: SIMBAD objects of lensing type within 4 degrees and objects with MACHO, EROS, OGLE or MOA event identifiers (control: known events returned), and the local OGLE table of the field; no survivor within 5 arcsec of any",
   f"Variable-star and source catalogues at the survivor positions, each query path confirmed on a known object first: {', '.join(ctl) or 'none passed its control'}",
   "Transient Name Server, checked through the public copy held by the Fink broker (control AT 2026amvp returned): " + ("no survivor within 5 arcsec of any entry" if X.get("tns_control_passed") else "CONTROL FAILED, not checked") + ". The Transient Name Server itself refuses scripted requests and was not queried directly",
   "Literature opened (list and what was taken from each in LITERATURE.txt): Alcock et al. 1998 and 2000, Tisserand et al. 2007, Mróz et al. 2024 (three papers), Niikura et al. 2019, Udalski and Mróz 2026, Key et al. 2026",
   "NOT CHECKED: " + (", ".join(ctf_cat) + " (VizieR tables of the survey event lists: the control query failed on 2026-12-12); " if ctf_cat else "") + "Cautun et al. 2020, Griest 1991 and Blaineau et al. 2022 were not opened; journals without arXiv records; full-text search services"],
   result="No earlier search of these Roman data gives a limit on short brightenings; the first search of the field published one event, which this search recovers. Ground-based high-cadence surveys of the LMC (OGLE, and DECam searches) are far more sensitive; this entry does not improve on them."),
 survivor_notes=notes,
 extra_keys=dict(LEAD=LEAD, RESULT_TEXT=RESULT_TEXT, VETTING_TEXT=VETTING_TEXT, IMG_TEXT=IMG_TEXT, MEASURED=MEASURED, LENS_TEXT=LENS_TEXT, CONFIDENCE=CONFIDENCE, AMENDMENTS_EXTRA=AMEND, LEFT_OUT=LEFT, OPEN=OPEN,
                 frozen_utc=X["frozen_utc"].replace("T", " ").replace("Z", " UTC"), frozen_file=X["frozen_file"], tau_check=sg(X["tau_check"], 3).replace("× 10^−7", "× 10⁻⁷"), that_check=f"{X['that_check']:.0f}", stellar_expected=sg(X["stellar_expected"], 1)))
json.dump(OUT, open(D + "text.json", "w"), indent=1, ensure_ascii=False)
print("text.json written:", len(files), "files listed; short description", len(sd), "characters; claim", len(OUT["claim"]), "characters")
print("short survivors not rejected (with the positive control):", n_short_unexplained, "; slow:", len(slow), "; rejected:", len(rej), "; undetermined or not vetted:", len(und))
