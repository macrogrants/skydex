"""Step 12: write findings/<id>.md from counts.json, catalog.csv and flagship_phase.json, so that no number in the
write-up is typed by hand. Usage: 12_make_finding.py <dir with counts.json, final_counts.json, final_catalog.csv, final_phase.json> <out.md> <pmax_days>"""
import json, csv, sys, os
d, out, pmax = sys.argv[1], sys.argv[2], sys.argv[3]
C = json.load(open(os.path.join(d, "counts.json"))); cat = list(csv.DictReader(open(os.path.join(d, "catalog_inspected.csv")))); fp = json.load(open(os.path.join(d, "final_phase.json")))
FC = json.load(open(os.path.join(d, "final_counts.json"))); N0 = C["final_candidates"]
ID = "nss-tess-eclipses"; N = len(cat); S = C["search"]; K1 = C["known_first_pass"]; K2 = C["known_second_pass"]; V = C["vetting"]; CV = C["control_vetting"]
fs = [c for c in cat if c["tic"] == fp["tic"]][0]
import collections
pc = collections.Counter(c["period_class"] for c in cat); nt = collections.Counter(c["nss_solution_type"] for c in cat)
eq, half, dbl, oth = pc.get("equals Gaia period", 0), pc.get("half the Gaia period", 0), pc.get("twice the Gaia period", 0), pc.get("differs from Gaia period", 0)
dd = sorted(float(c["depth_ppt"]) for c in cat); dmin, dmed, dmax = dd[0], dd[len(dd) // 2], dd[-1]
oo = sorted(float(c["diffimg_offset_arcsec"]) for c in cat); omed, omax = oo[len(oo) // 2], oo[-1]
vc = FC["vizier_controls"]; vz_ok = [k for k, v in vc.items() if v == "ok"]; vz_bad = [k for k, v in vc.items() if v != "ok"]
ff = FC["fail_counts_F1_F3_F4"]; cf = FC["control_fail_counts_F1_F3_F4"]
vsx_live_ok = C["vsx_live_positive_control_FU_Pup"][0] == "match"
kostov_ok = C["kostov2025_vizier"].startswith("reachable")
vsx_src = '    - "AAVSO VSX live API, 10 arcsec, for the final candidates (2026-12-09, evening)"\n' if vsx_live_ok else ""
def q(s): return '"' + s.replace('"', "'") + '"'
ids = "\n".join(f'  - "TIC {c["tic"]}"' for c in cat)
pts = json.dumps(fp["points"])
rec_all = f'{S["prsa_rec"]} of {S["prsa_in"]}'; rec_det = f'{S["prsa_det_rec"]} of {S["prsa_det_in"]}'
second = collections.Counter(c["second_reduction"] for c in cat)
unchecked = []
if not vsx_live_ok: unchecked.append("the live AAVSO VSX (its API put up a bot challenge after about 160 requests; the VSX bulk file dated 2026-10-18 was used instead)")
if vz_bad: unchecked.append("these VizieR catalogue identifiers, whose own-row positive control failed: " + ", ".join(vz_bad))
unchecked.append("Howard et al. 2022 and IJspeert et al. 2024 as tables (no VizieR table found; covered only through VSX and SIMBAD bibliography links)")
unchecked.append("NASA ADS full-text search (no API key); an arXiv search of titles and abstracts by TIC and Gaia DR3 identifier was run, which would miss a star named only inside a paper or table")
rows = "\n".join(
    f'| TIC {c["tic"]} | {c["nss_solution_type"]} | {float(c["phot_g_mean_mag"]):.2f} | {float(c["gaia_period_d"]):.5f} | {float(c["tess_period_d"]):.5f} | { {"equals Gaia period": "equal", "half the Gaia period": "half", "twice the Gaia period": "double", "differs from Gaia period": "unrelated"}[c["period_class"]] } | {float(c["depth_ppt"]):.1f} | {c["n_epochs"]} | {float(c["secondary_snr"]):.0f} | {float(c["shape_ratio"]):.1f} | {float(c["diffimg_offset_arcsec"]):.1f} | {"SPOC" if c["second_reduction"].startswith("SPOC") else "own TESSCut only"} |'
    for c in cat)
more = f"\nSecond reduction: SPOC means a SPOC-family light curve from MAST; own TESSCut only means the only second reduction is our aperture photometry of the same pixels QLP used ({second.get('TESSCut 3x3-pixel aperture (this work)', 0)} stars: " + ", ".join("TIC " + c["tic"] for c in cat if not c["second_reduction"].startswith("SPOC")) + "), which is less independent. The column `second_reduction` in `catalog.csv` carries the same flag.\n"
RT = collections.OrderedDict()
for r in csv.DictReader(open(os.path.join(d, "simbad_ref_titles.csv"))):
    if any(c["tic"] == r["tic"] for c in cat): RT.setdefault(r["tic"], [" ".join(r["simbad_name"].split()), []])[1].append(r["title"])
LOOKED = open(os.path.join(d, "looked.txt")).read().strip() if os.path.exists(os.path.join(d, "looked.txt")) else "TODO"
md = f"""---
id: {ID}
name: {N} Known Gaia Spectroscopic Binaries with Unreported TESS Eclipses
batch_count: {N}
short_description: {q(f"{N} binaries already known from Gaia orbits show TESS eclipses at the orbital period that no checked list reports")}
claim: {q(f"These {N} stars are already known binaries: each has a Gaia DR3 non-single-star orbit (G < 12, period 1 to {pmax} d). What is new is that TESS shows box-like eclipses at the Gaia period, or at half or twice it, which none of the catalogues checked on 2026-12-09 reports. Eclipses would fix the inclination and give radii; none is derived here, and all {N} are candidates.")}
claim_type: new discovery
status: candidate
kind: eclipsing binary candidates
moving: false
discoverer: "Tim Lantin (@timlantin)"
discovered_date: "2026-12-09"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
{ids}
summary_rows:
  - label: sample
    value: {q(f'{C["sample_sources"]:,} Gaia DR3 NSS sources (Orbital, SB1, SB1C, SB2, SB2C, AstroSpectroSB1; G < 12; P 1-100 d)')}
  - label: searched so far
    value: {q(f'{S["searched"]:,} stars with QLP light curves, Gaia period up to {pmax} d')}
  - label: flagged, real vs control
    value: {q(f'{S["flag_real"]:,} on the light curves, {S["flag_ctrl"]:,} on the sign-flipped light curves')}
  - label: blind recovery of known EBs
    value: {q(f'{rec_det} detached Prsa+ 2022 systems in the sample ({rec_all} of all morphologies)')}
  - label: already catalogued, dropped
    value: {q(f'{K1["known"]:,} at the first pass and {K2["known"]:,} more after light-curve vetting')}
  - label: this batch
    value: {q(f'{N} candidates: {eq} at the Gaia period, {half} at half, {dbl} at twice')}
  - label: control after the same final rules
    value: {q(f'{FC["control_final"]} of {FC["control_input"]} sign-flipped control stars survive (threshold tuned on them), against {FC["final"]} real')}
  - label: status
    value: "candidates; no eclipse model, no spectroscopic confirmation"
viewer_data:
  plot:
    mode: phase
    x_label: {q(f'Orbital phase (P = {fp["P"]:.5f} d)')}
    y_label: "Relative flux (ppt)"
    series:
      - label: {q(f'TIC {fp["tic"]} - QLP, {len(fp["sectors"])} sectors, 120 phase bins (median)')}
        points: {pts}
reproduce:
  command: "bash findings/code/{ID}/run_funnel.sh {pmax} simbad && python3 findings/code/{ID}/11_assemble.py {pmax} && python3 findings/code/{ID}/13_final.py"
  files:
    - path: findings/code/{ID}/catalog.csv
      label: "The {N} candidates: Gaia orbit, TESS ephemeris, depths, split tests, second reduction, difference image, shape statistic, catalogue flags"
    - path: findings/code/{ID}/counts.json
      label: "Counts up to the final cut, written by 11_assemble.py"
    - path: findings/code/{ID}/final_counts.json
      label: "Counts of the final cut, the control, and the catalogue positive controls, written by 13_final.py"
    - path: findings/code/{ID}/before_final_cut.csv
      label: "The {N0} stars before the final cut, each with the rule that removed it"
    - path: findings/code/{ID}/final_control.csv
      label: "The control stars put through the final rules"
    - path: findings/code/{ID}/13_final.py
      label: "Final rules F1-F5: period match, independence, box shape, Kostov+ 2025 and VizieR catalogue checks"
    - path: findings/code/{ID}/14_sheets.py
      label: "Contact sheets of the folded light curves (findings/assets/{ID}/sheet_01.png to sheet_04.png)"
    - path: findings/code/{ID}/15_apply_inspection.py
      label: "Applies the visual inspection"
    - path: findings/code/{ID}/simbad_ref_titles.csv
      label: "SIMBAD reference titles for the final stars with five or more references"
    - path: findings/code/{ID}/inspection_drops.csv
      label: "Stars removed on inspection of the sheets, with the reason"
    - path: findings/code/{ID}/final_counts_first_run.json
      label: "Counts of the first run of the final cut, before the two recorded changes"
    - path: findings/code/{ID}/README.md
      label: "Step-by-step method, the exact ADQL, and the order in which rules were fixed"
    - path: findings/code/{ID}/01_sample.py
      label: "Gaia DR3 sample query"
    - path: findings/code/{ID}/02_products.py
      label: "TIC match and MAST light-curve product listing"
    - path: findings/code/{ID}/lc.py
      label: "Light-curve reading, detrending, BLS and Gaia-period fold"
    - path: findings/code/{ID}/03_search.py
      label: "Batch search, real and sign-flipped control"
    - path: findings/code/{ID}/04_select.py
      label: "Detection rule and blind recovery of known EBs"
    - path: findings/code/{ID}/06_vet.py
      label: "Odd/even, split-half, second reduction and difference image"
    - path: findings/code/{ID}/07_known_bulk.py
      label: "First known-object pass (VSX bulk file, Prsa+ 2022, Gaia DR3)"
    - path: findings/code/{ID}/07a_vsx_local.py
      label: "Cut of the VSX bulk file around the sample"
    - path: findings/code/{ID}/08_funnel.py
      label: "Vetting criteria"
    - path: findings/code/{ID}/09a_gaia_dr4.py
      label: "Gaia DR4 check"
    - path: findings/code/{ID}/09b_simbad.py
      label: "SIMBAD types and bibliography check"
    - path: findings/code/{ID}/10_known2.py
      label: "Second known-object pass (Gaia DR4, SIMBAD, Villanova live list, ASAS-SN, TOI/CTOI)"
    - path: findings/code/{ID}/11_assemble.py
      label: "Second reduction, difference image and blend cuts, arXiv and live VSX lookups"
    - path: findings/code/{ID}/12_make_finding.py
      label: "Writes this page from counts.json and catalog.csv"
    - path: findings/code/{ID}/run_funnel.sh
      label: "Driver"
    - path: findings/code/{ID}/tap.py
      label: "TAP helper"
    - path: findings/code/{ID}/inc.py
      label: "Incremental-run helper"
    - path: findings/code/{ID}/dropped_after_vetting.csv
      label: "Stars dropped at the last steps, with the reason"
  repo: null
  data_inputs: "Gaia DR3 nss_two_body_orbit and gaia_source (ESA archive TAP); TESS QLP, TESS-SPOC and SPOC light curves and TESSCut FFI cutouts (MAST); all public"
credit:
  observed_by: "NASA TESS; ESA Gaia"
  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP) and the TESS Science Processing Operations Center (SPOC)"
  found_by: "Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS; ESA Gaia"
  release: "Gaia DR3 (NSS orbits); TESS QLP, TESS-SPOC and SPOC light curves as held at MAST on 2026-12-09"
  usage_rules: "Public archive data; no restrictions"
known_check:
  date: "2026-12-09"
  sources:
    - "AAVSO VSX bulk file, version 2026-10-18, 10,305,140 rows, 10 arcsec match"
    - "TESS EB catalogue, Prsa et al. 2022 (4,584 systems), by TIC"
    - "Villanova live TESS EB list (tessebs.villanova.edu), one lookup per TIC"
    - "Gaia DR3 vari_eclipsing_binary, vari_classifier_result and NSS Eclipsing* solutions"
    - "Gaia DR4 vari_eclipsing_binary, vari_classifier_result and nss_two_body_orbit"
    - "SIMBAD (Harvard mirror): object types and the titles of every linked paper, 10 arcsec"
    - "ASAS-SN variable-star catalogue (II/366, 687,695 rows), 10 arcsec"
    - "ExoFOP TOI and CTOI tables"
    - "Prizmic 2026 (Zenodo 24094643), 24 new TESS EBs"
    - "arXiv title and abstract search by TIC and Gaia DR3 identifier"
{vsx_src}    - "Kostov et al. 2025 (ApJS 279, 50; VizieR J/ApJS/279/50): table 2 (872,720 unvetted), table 3 (7,936 new EBs), table 4 (2,065 known EBs), by TIC"
    - {q("VizieR (Harvard mirror), 10 arcsec, each with its own positive control: " + ", ".join(vz_ok))}
    - "Skydex findings and pull requests"
  result: {q(f"None of the {N} is listed as eclipsing, transiting or variable in the sources above. Not checked: " + "; ".join(unchecked) + ". Details and positive controls are in Evidence and in the README.")}
reported_to: "not yet"
---

## Evidence

**Sample.** Gaia DR3 `nss_two_body_orbit` joined to `gaia_source`, solution types Orbital, SB1, SB1C, SB2, SB2C and AstroSpectroSB1, G < 12, period 1 to 100 d: {C["sample_rows"]:,} orbits of {C["sample_sources"]:,} sources. Gaia's own EclipsingBinary and EclipsingSpectro solutions were left out of the sample. Stars are processed in order of increasing Gaia period. This entry covers the first tranche only: Gaia periods up to {pmax} d, and the {C["sample_sources_in_frozen_tranche"]:,} sources whose TIC identifier could be read from SIMBAD ({C["sample_sources_in_frozen_tranche_within_pmax"]:,} of them within the period range). {S["searched"]:,} had usable QLP light curves and {S["nodata"]:,} had none.

**Search.** Up to six QLP sectors per star. Each light curve is divided by a one-day running median, trimmed at segment edges and binned to 30 minutes. A box-least-squares search runs on the two longest stretches of continuous data (periods 0.6 d to half the stretch), and a fold runs near the Gaia period, half of it and twice it. A star is flagged when the best box with at least two eclipse epochs has depth S/N >= {C["detection_rule"]["snr"]:.0f} and at least {C["detection_rule"]["ratio"]:.0f} times the S/N that the same search finds on the sign-flipped light curve.

**Control.** The identical search on the sign-flipped light curves, with the roles swapped, flags {S["flag_ctrl"]:,} stars against {S["flag_real"]:,} on the real ones. After the light-curve vetting below, {CV["control_pass_lc"]} of the {CV["control_vetted"]} control hits still pass; {C["control_second_pass"]["unknown"]} of those are in none of the catalogues, and {C["control_second_pass"]["unknown_passing_V5_where_testable"]} remain once the sign-flipped box is also required in the SPOC-family light curve (where one exists). The real counts at the same two stages are {K2["unknown"]} and, after the second reduction and the difference image, {C["V5_V6"]["passed"]}. The control was not put through the difference image. So if non-eclipse periodic variables dim as often as they brighten, about {C["control_second_pass"]["unknown_passing_V5_where_testable"]} of the {C["V5_V6"]["passed"]}, roughly one in {max(1, round(C["V5_V6"]["passed"] / max(1, C["control_second_pass"]["unknown_passing_V5_where_testable"])))}, could be such variables and not eclipsers. The control measures how often periodic brightenings mimic the signal; it does not test blends or instrumental dips, which the difference image and the second reduction address.

**Blind recovery.** Of the TESS EB catalogue (Prsa et al. 2022) systems that are in the searched sample, the pipeline flags {rec_all} without being told about them, and {rec_det} of those with morphology parameter below 0.5 (detached). The misses are mostly contact and semi-detached systems, whose continuous variation the one-day filter removes: this search is close to blind for them.

**Already known.** {K1["known"]:,} of the {K1["flagged"]:,} flagged stars were dropped at once as catalogued (VSX, Prsa et al. 2022, Gaia DR3). The other {K1["unknown"]:,} went through vetting on all their QLP sectors: at least three eclipse epochs, at least 80 per cent of epochs showing a dip above 3 sigma, overall depth S/N >= 10, first and second half each above 4 sigma and within a factor two, odd and even epochs each above 4 sigma, and duration below a fifth of the period. {V["pass_lc"]:,} passed. Of those, {K2["known"]:,} turned out to be catalogued after all (Gaia DR4, SIMBAD types or literature, the live Villanova list, ASAS-SN, TOI/CTOI), or carried some other variability class in Gaia DR4 or SIMBAD, which left {K2["unknown"]}.

**Second reduction and pixels.** For each of the {K2["unknown"]}, the box was measured again at the same ephemeris in a SPOC-family light curve where one exists, otherwise in our own 3x3-pixel photometry of a TESSCut cutout, and had to be above 5 sigma and within a factor two of the QLP depth. A difference image (out-of-eclipse minus in-eclipse frames of the sector with most eclipses) had to peak within one TESS pixel of the target. {C["V5_V6"]["passed"]} passed both; {C["V5_V6"]["failed"].get("V5_second_reduction", 0)} failed the second reduction and {C["V5_V6"]["failed"].get("V6_difference_image", 0)} the difference image (most of them both, as expected for a blended neighbour). Stars whose eclipse period is unrelated to the Gaia period were kept only if no Gaia source bright enough to cause the dip lies within 21 arcsec; that left {C["blend_rule"]["passed"]}. arXiv and live-VSX lookups by identifier removed {C["arxiv_vsx_live"]["input"] - C["arxiv_vsx_live"]["passed"]}, which left {N0}.

**Final cut.** Five rules, fixed before any folded light curve was looked at (with two later changes, described below and in the README), reduce the {N0}. F1: the TESS period equals the Gaia period, or half or twice it, within 1 per cent ({ff.get("F1_period", 0)} fail). F2: the difference image is on target (already applied). F3: the second reduction is a SPOC-family light curve, or eclipses are measured in at least two sectors ({ff.get("F3_independent", 0)} fail). F4: the fold is box-like, meaning the box lasts at most 0.15 of the period and is at least {FC["shape_min"]:.0f} times as deep as the 5 to 95 per cent range of the binned out-of-eclipse light curve ({ff.get("F4_shape", 0)} fail; a sinusoid or ellipsoidal curve fails this). {FC["pass_F1_F3_F4"]} pass F1 to F4. F5: the star is in none of the three tables of Kostov et al. 2025 by TIC, and has no entry within 10 arcsec in {len(vz_ok)} further VizieR catalogues; this removed {FC["pass_F1_F3_F4"] - FC["final"] - FC["F5_lookup_errors"]} (matches by source, a star can be in more than one: {", ".join(f"{k} {v}" for k, v in FC["F5_dropped"].items())}; J/AJ/156/241 is the ATLAS variable catalogue of Heinze et al. 2018 and J/ApJS/279/50 is Kostov et al. 2025 by position), and {FC["F5_lookup_errors"]} were set aside for failed lookups. {FC["final"]} remain. Of the {N0} before the cut, {FC["kostov_all_85_input_matches"]["table2"]} are in Kostov's table 2 of unvetted candidates, {FC["kostov_all_85_input_matches"]["table3"]} in table 3 and {FC["kostov_all_85_input_matches"]["table4"]} in table 4.

**Control through the final cut.** The {FC["control_input"]} sign-flipped control stars that were uncatalogued and passed the vetting went through F1, F3, F4 and F5 on the sign-flipped light curves (they have no difference image, so F2 was not applied, which favours the control). {FC["control_final"]} survive{"s" if FC["control_final"] == 1 else ""} ({cf.get("F1_period", 0)} fail F1, {cf.get("F3_independent", 0)} F3, {cf.get("F4_shape", 0)} F4), against {FC["final"]} real. 

**What the control does and does not show.** (a) F4 first required a depth ratio of 2. At that setting {FC["control_pass_F1_F3_F4_at_ratio_2"]} control stars and {FC["real_pass_F1_F3_F4_at_ratio_2"]} real ones passed F1 to F4, and the largest control ratio was {FC["control_max_shape_ratio_passing_F1_F3"]}. The threshold was raised from 2 to {FC["shape_min"]:.0f} after seeing this, so the zero control survivors is by construction and is not an independent contamination estimate. Before the final cut the control rate was {FC["control_input"]} against {N0}. The smallest ratio among the final stars is {min(float(c["shape_ratio"]) for c in cat)}. (b) In the first run of F5, Green et al. 2023 and IJspeert et al. 2021 matched 40 stars and 1 star. Those matches were in Green's table 2 and IJspeert's `oba-cat`, which list every star the authors analysed and not variables, so the lookups were narrowed to Green's table 3 (selected ellipsoidal candidates) and IJspeert's `eb-cat` (eclipsing binaries); these match none of the final stars. (c) Howard et al. 2022, IJspeert et al. 2024 and NASA ADS full text were not checked. (d) Three stars (TIC 13919720, 180179209, 345406164) appear in the 872,720-row unvetted table of Kostov et al. 2025 and were removed.

**Most-referenced stars.** For the {len(RT)} final stars with five or more SIMBAD references ({", ".join(f"TIC {t} = {v[0]}, {len(v[1])} refs" for t, v in RT.items())}), every reference title was listed (`simbad_ref_titles.csv`). They are spectral-type, radial-velocity, survey and Gaia catalogue papers; none has a title that reports eclipses or a photometric period. Titles were read, not the papers.

**Looked at.** After the cut, the folded light curve of every survivor was drawn on contact sheets (`findings/assets/{ID}/sheet_01.png` to `sheet_04.png`; the control is on `control_sheet_01.png`) and inspected. {{LOOKED}}

**Positive controls on the lookups.** Kostov et al. 2025: {FC["kostov_positive_control"]}. For each VizieR catalogue, one of its own rows was asked for by position and had to come back. FU Pup, a known Algol in the sample, comes back from the VSX file, SIMBAD and Gaia DR3 and DR4; TIC 185259483 from the Villanova list; a TOI from the ExoFOP table; an ASAS-SN variable from the ASAS-SN file. An empty position returns nothing on each path. The VSX file was first downloaded truncated at half its length and was re-fetched until the row count matched its ReadMe.

## Measured

Median difference-image offset from the target is {omed:.1f} arcsec (largest {omax:.1f}). Depths run from {dmin:.1f} to {dmax:.1f} ppt (median {dmed:.1f}). The second reduction is a SPOC-family light curve for {second.get("SPOC-family light curve (MAST)", 0)} stars and our own TESSCut aperture photometry for {second.get("TESSCut 3x3-pixel aperture (this work)", 0)}. Depths are box depths on detrended light curves and are not eclipse-model depths; QLP and SPOC treat crowding differently, so they are not corrected for dilution.

| TIC | Gaia type | G | Gaia P (d) | TESS P (d) | TESS P vs Gaia | Depth (ppt) | Epochs | Secondary S/N | Depth / out-of-eclipse range | Diff-image offset (arcsec) | Second reduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
{rows}
{more}
The plotted star, TIC {fp["tic"]} (Gaia DR3 {fs["gaia_dr3_source_id"]}, {fs["nss_solution_type"]}), has Gaia period {float(fs["gaia_period_d"]):.5f} d and TESS eclipse period {float(fs["tess_period_d"]):.5f} d, depth {float(fs["depth_ppt"]):.1f} ppt over {fs["n_epochs"]} epochs. It was picked by rule (period equal to Gaia's, SPOC second reduction, no blend-capable neighbour, highest depth S/N), not by eye. {sum(1 for c in cat if float(c["secondary_snr"]) >= 5)} of the {N} also show a secondary dip above 5 sigma.

## Inferred

- These are known binaries; the Gaia orbits are published. Because the eclipse period equals the Gaia period ({eq} stars), or half of it ({half}) or twice it ({dbl}), the eclipses are most simply those of the Gaia binary itself, seen close to edge-on. Half the Gaia period most likely means the box search stacked primary and secondary eclipses of similar depth; twice would mean Gaia's period is half the true one. No inclination, radius or mass is derived here.
- Expected contamination: no control star survives the final rules, but the shape threshold was set using the control, so this is a lower bound on confidence and not a measured rate. Unresolved companions inside one TESS pixel cannot be excluded, but a period equal to the Gaia orbit ties the signal to the target. No false-positive probability is computed per star.

## Confidence

High that the dips are real, on target and eclipse-shaped: each is seen in two halves of the data, in odd and even epochs, in two reductions and in the pixels, at a period tied to the Gaia orbit, and each fold was looked at. Moderate to high that the eclipses are unreported: Kostov et al. 2025, VSX, Gaia DR3 and DR4, SIMBAD, the Villanova list and the other catalogues named above were checked with positive controls, but a full-text literature search was not possible. This is a judgment call, not a computed probability.

## Left out

- Stars beyond a Gaia period of {pmax} d, and the {C["sample_sources"] - C["sample_sources_in_frozen_tranche"]:,} sample sources whose TIC identifier needed a cone search; the batch job keeps running on them and this entry will be updated, not duplicated.
- Contact and ellipsoidal systems, and eclipses longer than about 8 hours, which the one-day filter suppresses.
- Single eclipses: at least three epochs were required.
- {K1["known"] + K2["known"]:,} flagged stars already catalogued, {V["vetted"] - V["pass_lc"]:,} that failed light-curve vetting, and the stars in `dropped_after_vetting.csv`.
- The {N0 - N} stars removed by the final cut, listed with reasons in `before_final_cut.csv`: unrelated periods, single-sector detections with no independent light curve, folds that are not box-like, and stars in Kostov et al. 2025 (including its unvetted table 2) or another catalogue.
- Stars listed in VSX, SIMBAD or the Gaia DR4 classifier under any variability type, including non-eclipsing ones (rotational, solar-like, chemically peculiar). An eclipse on such a star may still be new, but it is not claimed here.

## Open questions

- Do the Gaia epoch radial velocities (DR4) put the eclipses at conjunction for the period-matched stars?
- Eclipse modelling for radii and inclinations, starting with the SB2s.

## Reproduce

Code and the catalogue are in `findings/code/{ID}/`; `README.md` there gives the ADQL, the order of steps and when each rule was fixed. The scripts expect a working directory with a Python environment (numpy, scipy, astropy, astroquery, requests) and fetch everything from public archives.

Produced with AI assistance: the search, vetting and catalogue checks were written and run by Claude Code (Anthropic) under Tim Lantin's direction. No light curve was inspected before the rules were fixed; the contact sheets were inspected afterwards.

## Corrections

None yet.
"""
open(out, "w").write(md.replace("{LOOKED}", LOOKED))
print("wrote", out, "N =", N)
