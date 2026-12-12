"""Build the muse_deepvar limits entry + tables bundle in skydex/muse_deepvar/."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import numpy as np, pandas as pd, shutil

ROOT = "."; OUT = f"{ROOT}/work/muse_deepvar/results"; FIG = f"{ROOT}/work/muse_deepvar/figs"
ID = "roman-pfac-periodic-variable-search-limits"
DEST = f"{ROOT}/skydex/muse_deepvar/{ID}"; os.makedirs(DEST, exist_ok=True)
for f in ["ensemble_offsets.png", "power_amp.png", "folded_diagnostics.png", "injection_recovery.png"]:
    shutil.copy(f"{FIG}/{f}", f"{DEST}/{f}")

# tables bundle (concatenated, with ### headers)
parts = []
def add(name, path, max_lines=None):
    txt = open(path).read().splitlines()
    if max_lines: txt = txt[:max_lines]
    parts.append(f"### {name}\n" + "\n".join(txt))
add("epoch_inventory_counts.txt", f"{OUT}/epoch_inventory.csv")
add("jitter.csv", f"{OUT}/jitter.csv")
add("ensemble_offsets.csv", f"{OUT}/ensemble_offsets.csv")
ls = pd.read_csv(f"{OUT}/ls_all.csv")
ls.sort_values("amp", ascending=False).head(25).to_csv(f"{OUT}/_tmp_topamp.csv", index=False)
add("ls_top25_by_amp.csv", f"{OUT}/_tmp_topamp.csv"); os.remove(f"{OUT}/_tmp_topamp.csv")
ls.sort_values("power", ascending=False).head(15).to_csv(f"{OUT}/_tmp_toppow.csv", index=False)
add("ls_top15_by_power.csv", f"{OUT}/_tmp_toppow.csv"); os.remove(f"{OUT}/_tmp_toppow.csv")
add("vet_diagnostics.csv", f"{OUT}/vet_diagnostics.csv")
add("summary.txt", f"{OUT}/summary.txt")
add("build_log.txt", f"{OUT}/build_log.txt")
add("catalogue_checks.log", f"{OUT}/catalogue_checks.log")
add("vsx_vizier.log", f"{OUT}/vsx_vizier.log")
add("const_chi2_note.txt", f"{OUT}/jitter.csv")
open(f"{DEST}/tables.txt", "w").write("\n\n".join(parts) + "\n")

short = "No sine variable >=20% among 2,649 bright PFAC stars; eclipse recovery is poor and stated"
assert len(short) <= 120, len(short)
entry = f"""---
id: {ID}
name: 'Roman commissioning images: periodic-variable census of bright point sources in the PFAC deep field (program 1084), and its limits'
short_description: '{short}'
claim: 'A frozen Lomb-Scargle period search was applied to per-exposure Level-4 catalogue light curves of 2,649 bright, isolated point sources (AB 17 to 22 in F158) in the PFAC deep field (program 1084), using 250 cached exposures over 12 nights from 2026-10-01 to 2026-12-07 (66.7 d) in five filters (F087, F106, F129, F158, F184). No star passes the frozen screen (power >= 0.30, Baluev FAP <= 1e-4, fractional sine semi-amplitude >= 0.15, amplitude significance >= 6). Only three stars reach semi-amplitude >= 0.15 and all fail the power cut (0.29 at the 30 d grid edge, 0.26 and 0.05); phase-folded inspection shows isolated low points or single wild date-filter cells, not coherent periodic variation, and no diagnostic star shows agreeing per-filter periods and split-half replication. Injected sinusoids with semi-amplitude 0.20 to 0.40 are recovered by the identical screen in 98.7 to 100 per cent of trials at every period from 0.3 to 20 d, so the null result excludes such variables in the searched sample at the 95 per cent level above a fraction of 0.11 per cent of searched stars; at semi-amplitude 0.10 recovery is 0 per cent only because of the frozen 0.15 amplitude cut, although the correct period is still recovered in 98 to 100 per cent of those trials. Sensitivity to narrow eclipses is poor: 5 per cent duty-cycle eclipses of depth 0.5 pass the screen in only 33 to 37 per cent of trials and with the correct period in at most 1.3 per cent, so no comparable eclipsing-binary limit is claimed. Five of sixty (date,filter) cells show field-wide ensemble offsets of 2.2 to 5.7 per cent (worst 2026-12-06 F087, -5.7 per cent; none reaches the 10 per cent level seen in the EDFS F062 case of wave 2); those cells were corrected by the frozen rule before searching. Catalogue errors are underestimated by a factor of about five for this sample (median constant-fit chi-square/dof 57 with raw errors); a per-filter jitter of 1.3 to 1.7 per cent was therefore added in quadrature before the search, as recorded in a dated rules amendment made before any period search.'
claim_type: null-result
status: candidate
kind: periodic-variable-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/power_amp.png
    label: 'Frozen screen plane for the 2,649 searched stars (blue) and 2,000 within-filter time scrambles of constant-ensemble stars (orange). Red dashed lines are the frozen cuts (power 0.30, semi-amplitude 0.15). No real star and no scramble passes both cuts; the three real stars above the amplitude line fail on power and are the outlier-driven diagnostics discussed in the text.'
  - src: findings/assets/{ID}/folded_diagnostics.png
    label: 'Phase-folded catalogue light curves at the best Lomb-Scargle period for the five highest-amplitude stars. Each is flat within a few per cent apart from isolated low points or whole wild date-filter cells (e.g. rid 61772: 2026-10-07 F158 at -89 per cent, 2026-10-14 F087 at +103 per cent); none shows a coherent periodic waveform.'
  - src: findings/assets/{ID}/ensemble_offsets.png
    label: 'Per-(date,filter) ensemble offsets: median over searched stars of flux/median-flux - 1, in per cent. Five cells exceed the frozen 2 per cent correction threshold (red dashed); none reaches 10 per cent. This is the PFAC analogue of the EDFS F062 +16 per cent epoch offset found in wave 2 (program 1062, not this field).'
  - src: findings/assets/{ID}/injection_recovery.png
    label: 'Injection recovery through the identical frozen screen (150 constant-ensemble light curves per configuration). Left: sinusoids pass in 98.7 to 100 per cent of trials at semi-amplitude 0.20 and 0.40 at all periods 0.3 to 20 d, and in 0 per cent at 0.10 by construction of the amplitude cut. Right: 5 per cent duty-cycle eclipses pass in only 3 to 37 per cent of trials and almost never at the correct period, so the search is not a sensitive eclipsing-binary census.'
  crosshair: false
  fov_arcsec: null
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
- Roman WFI program 1084 (PFAC deep field)
summary_rows:
- label: Stars searched (frozen sample)
  value: 2,649 of 2,656 sample stars (7 fail the >=40 point / >=6 date coverage rule)
  dim: 'AB 17-22 in F158, point-like (extended fraction <=0.2), isolated (nearest neighbour >=1.5 arcsec), >=20 F158 detections; median 123 points per star'
- label: Epochs used
  value: '250 exposures, 12 nights 2026-10-01 to 2026-12-07, F087/F106/F129/F158/F184'
  dim: 'cached per-exposure L4 set for PFAC pointing p00; the full program index has 445 exposures (195 more, mostly F158/F184 interleaved, plus prism) not in this search'
- label: Screen passers (frozen cuts)
  value: '0 real; 0 of 2,000 scrambles'
  dim: 'cuts: LS power >=0.30, Baluev FAP <=1e-4, semi-amplitude >=0.15, A/sigma>=6; period grid 0.15-30 d (4,427 frequencies)'
- label: Near-threshold diagnostics
  value: 11 stars vetted; 0 claim-ready
  dim: '3 with semi-amplitude >=0.15 (all power <0.30, outlier/cell driven); top-power stars have amplitudes 0.02-0.06 (systematics) and fail split-half replication'
- label: Injection recovery
  value: 'sine A>=0.20: 98.7-100%; sine A=0.10: 0% (cut) but period right 98-100%; eclipse depth 0.5: 33-37% pass, <=1.3% right period'
  dim: '150 constant-ensemble curves per configuration, periods 0.3-20 d (sine) and 1.7/3.5/9 d (eclipse, 5% duty)'
- label: 95% limits (searched sample only)
  value: 'sine A>=0.20 fraction <0.11%; eclipse depth>=0.5 duty-5% fraction <0.32%; depth 0.3 <1.4% (weak)'
  dim: '0 events, Poisson <3.0 expected, divided by injection efficiency; scoped to the 2,649 searched bright point sources, not the whole field'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure Level-4 catalogues reused read-only from the p1084_p00 aggregation in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No sine variable A>=20% in 2,649 PFAC stars; eclipse sensitivity poor (33-37% at depth 0.5)
  plot:
    mode: line
    x_label: Injected fractional semi-amplitude (sinusoid)
    y_label: Fraction passing the frozen screen (150 curves per period)
    y_ref: 0.5
    series:
    - label: "Sinusoid P=0.8 d"
      color: "#257de0"
      points:
      - [0.10, 0.0, 0.0]
      - [0.20, 1.0, 0.0]
      - [0.40, 1.0, 0.0]
    - label: "Eclipse depth, P=3.5 d, 5% duty"
      color: "#e07b39"
      points:
      - [0.30, 0.087, 0.0]
      - [0.50, 0.353, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the sample, light curves, search, controls and figures from the read-only aggregated Level-4 products named there.'
  data_inputs: 'Read-only per-exposure Level-4 detection table (p1084_p00 aggregation of the public Roman bucket) and master catalogue in this repository; the highz master catalogue for the position cross-check only; Skydex index in this repository'
---

## Evidence

Rules were frozen in a dated file before any period search (attached). The sample is defined from the PFAC master catalogue (3,257,839 linked sources) by frozen cuts only: F158 median flux between AB 17 and 22, extended fraction in F158 at most 0.2, nearest neighbour at least 1.5 arcsec, at least 10 px from an edge, at least 20 F158 detections, at least 40 detections in total and at least 3 filters with at least 5 detections. That gives 2,656 stars; 2,649 meet the additional search-coverage rule (at least 40 points, 6 distinct dates, 3 filters with at least 5 points). Light curves are the per-exposure Level-4 psf_flux values for those stars (328,365 points, median 123 per star, median formal relative error 0.28 per cent), matched at the catalogue position with median det-to-master offset 0.0035 arcsec, and cross-checked against the independent highz master catalogue: all 500 sampled stars have a counterpart within 1 arcsec (median separation 0.013 arcsec). No image_flags cut was applied in the primary analysis; the OTHER_BAD_PIXEL bit-30 fraction is 24.7 per cent of points and DO_NOT_USE bit 0 is 0.0 per cent, both measured rather than cut. Two dated pre-search amendments are recorded in the rules: (1) the per-(date,filter) ensemble offsets described below, with the frozen correction applied to five cells; (2) a per-filter jitter (F087 1.66, F106 1.63, F129 1.47, F158 1.47, F184 1.26 per cent) added in quadrature to the catalogue errors, because the raw errors give a median constant-fit chi-square/dof of 57 for this sample. A later implementation bug in the amplitude column (full-cycle extrapolation instead of the amplitude at sampled phases) was found by checking the top-amplitude stars against their data ranges, fixed, and the full search rerun; powers and FAPs were unaffected and no threshold was changed.

## Measured

- **Search.** Lomb-Scargle (astropy, fit_mean) on the filter-normalised fractional flux series of each searched star, period grid 0.15 to 30 d (4,427 frequencies, step 1/(10 x 66.7 d)). Frozen screen: power at least 0.30, Baluev FAP at most 1e-4, sampled-phase sine semi-amplitude at least 0.15, amplitude significance at least 6. Result: **0 of 2,649 pass**. For scale, 770 stars (29 per cent) have power at least 0.30 and 1,181 have Baluev FAP at most 1e-4, but their amplitudes are 0.02 to 0.06 — time-correlated catalogue systematics at the few-per-cent level, which is why the amplitude cut, not the analytic FAP, carries the screen. Only three stars reach semi-amplitude at least 0.15: rid 72628 (0.244, power 0.291, best period at the 30 d grid edge), rid 18560 (0.204, power 0.263, P=2.56 d) and rid 61772 (0.155, power 0.053, P=1.52 d). Phase-folded plots (figure 2) show flat light curves apart from isolated low points (72628: single points at -53, -74 and -88 per cent) or whole wild (date,filter) cells (61772: 2026-10-07 F158 median -89 per cent over 5 points, 2026-10-14 F087 +103 per cent over 12 points, 2026-12-06 F087 -88 per cent over 3 points). rid 99675 (next, amplitude 0.142) likewise has three wild F184 cells at about -38 per cent. These are catalogue-level cell/linkage artefacts in single visits, not periodic waveforms.
- **Vetting of diagnostics.** Eleven near-threshold stars (amplitude at least 0.10, or robust range at least 0.40, or top-5 power) were vetted: per-filter Lomb-Scargle, odd/even-date split halves, 200 within-filter scrambles each, bit-30-excluded rerun, and aperture/psf flux ratios in bright versus faint phase. **None** shows per-filter period agreement together with split-half replication: per-filter agreement is empty for all three amplitude stars, and split-half best periods disagree wildly for every diagnostic (e.g. rid 924680, the highest-power star at 0.727 with amplitude 0.047: halves at 8.5 and 1.4 d). Scramble p-values are small for the high-power stars (0.005) only because shuffling destroys the underlying time-correlated systematics; they do not rescue a period that fails split-half. Aperture/psf ratios are consistent between phases (0.58 to 0.69 in all cases), so the wild cells are not simple aperture-vs-psf blends, but a single-visit cell artefact cannot be a period claim in any case. Because no star passes the frozen screen, the pixel spot-check and latent-predecessor triggers of the frozen rules do not fire; no candidate rests on a single visit, and latent images are numerically negligible here (sample stars are AB 17 or fainter, so a 1.2e-4 persistence fraction contributes at most about 1 per cent of a median flux; the observed wild cells are 38 to 103 per cent and mostly negative, which latents cannot produce).
- **Controls.** (a) Scrambles: 2,000 within-filter time scrambles of 400 constant-ensemble stars (jitter-error chi-square/dof below 2; that subset is 2,294 of 2,649 stars) through the identical screen give 0 passes, maximum power 0.370 (99th percentile 0.250) and maximum amplitude 0.022 — the real stars' high powers at small amplitudes are therefore a real-data systematics floor, not a search artefact. (b) Injections into 150 constant-ensemble light curves with their real times and errors: sinusoids of semi-amplitude 0.20 and 0.40 pass in 98.7 to 100 per cent of trials at every period 0.3, 0.55, 0.8, 1.7, 3.5, 9 and 20 d, with the correct period recovered in essentially all passing trials; at semi-amplitude 0.10 the pass fraction is 0 per cent by construction of the frozen 0.15 cut, but the correct period is still the best peak in 98 to 100 per cent of trials. Narrow eclipses (5 per cent duty cycle) are poorly recovered by a sine search: depth 0.30 passes in 3.3 to 12.7 per cent of trials and depth 0.50 in 33 to 37 per cent, with the correct period in at most 1.3 per cent (the Lomb-Scargle peak lands on cadence aliases of the dip times).
- **Ensemble offsets (the EDFS lesson, checked in this field).** Wave 2 found a field-wide +16 per cent F062 epoch offset in program 1062 EDFS. The same check here (median flux/median - 1 over the searched sample per (date,filter), 60 cells) finds a maximum of -5.7 per cent (2026-12-06 F087), then 2026-12-01 F129 -4.0 per cent, 2026-12-07 F158 -2.7 per cent, 2026-12-01 F184 +2.5 per cent and 2026-12-01 F158 -2.2 per cent; all other cells are within 1.5 per cent. No cell reaches 10 per cent. The five cells at or beyond the frozen 2 per cent threshold were corrected in the primary search; the uncorrected sensitivity rerun is part of the claim-ready rules and is moot with zero passers. The 2026-12-01 visit is the least self-consistent night (offsets of both signs in different filters).
- **Catalogue checks.** Skydex index (match.py, 10 arcsec): three diagnostics have a table-row match — rid 61772 and rid 134116 appear in the published PFAC T-dwarf candidate tables and rid 126949 in the TDE search object list — in each case a position coincidence with another search's table, not a variable-star claim. VSX: **not checked** — the on-disk VSX bycatch tables (bulge, LMC, M13 fields) contain no rows in the PFAC box, and a VizieR B/vsx cone service attempt failed its control star (the control VSX name was absent from the response), so it is recorded as not checked rather than queried. SIMBAD: **not checked** — the Harvard TAP mirror returned HTTP 400 and the CDS endpoint 404 on control queries. Nothing has been sent to VSX or any other index.

## Inferred

Within the searched sample, the fraction of bright isolated point sources hosting a sinusoidal variable with fractional semi-amplitude at least 0.20 and period 0.15 to 30 d is below 0.11 per cent at 95 per cent confidence (0 events in 2,649 stars, Poisson upper limit 3.0 expected events, injection efficiency at least 0.987). For narrow eclipses the corresponding limits are far weaker and are stated only as screen-efficiency statements: below 0.32 per cent for depth at least 0.50 with a 5 per cent duty cycle (efficiency about 0.35), and below about 1.4 per cent for depth 0.30 (efficiency 0.03 to 0.13). These limits are scoped to the searched sample — 2,649 bright, isolated, multiply-observed point sources — and not to the whole PFAC field: of the 20,547 point-like master sources passing the flux cut, most lack the multi-date coverage in the cached 250-exposure set this search uses. Aliasing is severe at the long-period end and for individual stars: sampled-phase coverage at the best period is incomplete for many stars (median 9 of 10 phase bins occupied, but a tail below 0.6), and a true period near a visit-cadence alias (the grid contains peaks at exactly 2.56, 3.89 and 3.94 d shared by unrelated stars) can be misidentified even when a signal is present; the injection tests use the same cadence, so the quoted efficiencies already include this effect for sinusoids.

## Confidence

High confidence in the negative result for sinusoid-like variables at semi-amplitude at least 0.20 in the searched sample: the screen is demonstrably complete there (98.7 to 100 per cent injection recovery at all tested periods), the scrambles return no passers, and every near-threshold diagnostic fails independent replication (per-filter, split-half) with a visible catalogue-level cause (isolated points or single wild date-filter cells). Confidence in the eclipsing statements is deliberately low and quantified as such: the identical injections show the sine screen is the wrong tool for narrow dips at this cadence. The analytic Baluev FAPs are not trusted (29 per cent of real stars pass power/FAP-style cuts at amplitudes of a few per cent); all conclusions rest on the amplitude cut plus scrambles and injections through the identical code.

## Left out

- The 195 imaging exposures of the full 445-exposure program-1084 index that are not in the cached 250-exposure per-exposure set (mostly F158/F184 interleaved in the same visits, plus 16 prism exposures): adding them would increase per-star points by roughly half and could improve alias rejection, but they are not in the aggregated product this search reuses.
- Stars outside the frozen sample: fainter than AB 22, brighter than AB 17, extended, crowded (nearest neighbour below 1.5 arcsec), near edges, or with insufficient multi-date coverage in the cached set (the majority of point-like sources in the field). Blended or uncatalogued variables are invisible to a catalogue search by construction.
- Periods below 0.15 d or above 30 d, and non-sinusoidal waveforms (narrow eclipses, sawtooth RR Lyrae shapes are only detected through their fundamental sine component here).
- VSX and SIMBAD were not checked successfully (see above); a diagnostic star that is in fact a known variable would be flagged known only after a working cone service is available. Pixel-level verification and the latent-predecessor test were not run because no star passed the frozen screen to trigger them; no claim in this entry rests on an unverified single visit.

## Open questions

- What produces the wild single-(date,filter) cells (whole-cell flux shifts of -89 to +103 per cent for individual stars, e.g. rid 61772 on 2026-10-07 F158 and 2026-10-14 F087)? A per-cell source-linkage audit of the aggregated Level-4 table in those visits would settle whether these are mislinks to neighbours or detector-level scale errors.
- What sets the residual few-per-cent time-correlated systematics that give 29 per cent of constant stars Lomb-Scargle power above 0.30 at their real times (but not under scrambles)? Until per-detector-per-visit flux scales are reconciled at the 1 per cent level, analytic false-alarm probabilities for this catalogue aggregation are unusable and searches must rely on amplitude cuts and scrambles.
- Would a folded-dip (box least squares) search on the same light curves recover the injected eclipses that the sine screen misses, at an acceptable scramble false rate? The injections here predict the sine screen passes a third of depth-0.5 eclipses at wrong periods; a dedicated dip search was outside the frozen rules of this census.

## Reproduce

The attached code bundle contains the frozen dated rules with amendments, the sample and light-curve builder (read-only aggregated Level-4 products), the frozen Lomb-Scargle search, the scramble and injection controls, the diagnostic vetting and catalogue checks, the figures, and this entry builder. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle or is rebuilt by those scripts.
"""
open(f"{DEST}/{ID}.md", "w").write(entry)
print(f"wrote {DEST}/{ID}.md and tables.txt ({os.path.getsize(f'{DEST}/tables.txt')} bytes)")
