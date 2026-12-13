"""Build the muse_flare limits entry + tables bundle into skydex/muse_flare/.
No local paths in the entry text. Threads=1 FIRST."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import shutil
import pandas as pd

ROOT = "."; OUT = f"{ROOT}/work/muse_flare/results"; FIG = f"{ROOT}/work/muse_flare/figs"
ID = "roman-pfac-stellar-flare-search-limits"
DEST = f"{ROOT}/skydex/muse_flare/{ID}"; CODE = f"{DEST}/code"
os.makedirs(CODE, exist_ok=True)
for f in ("lc_candidates.png", "stamp_rid61772_2026-12-06.png", "stamp_rid134116_2026-12-01.png"):
    shutil.copy(f"{FIG}/{f}", f"{DEST}/{f}")
for f in ("01_screen.py", "02_inject.py", "03_pixel_latent.py", "04_catalogues.py",
          "05_figures_summary.py", "06_make_entry.py", "calio.py"):
    txt = open(f"{ROOT}/code/muse_flare/{f}").read().replace(ROOT, ".")
    open(f"{CODE}/{f}", "w").write(txt)
shutil.copy(f"{ROOT}/work/muse_flare/RULES.md", f"{CODE}/RULES.md")

# tables bundle
parts = []
for name, path in [("summary.txt", f"{OUT}/summary.txt"), ("events_real.csv", f"{OUT}/events_real.csv"),
                   ("pixel_check.csv", f"{OUT}/pixel_check.csv"), ("latent_check.csv", f"{OUT}/latent_check.csv"),
                   ("injection_summary.csv", f"{OUT}/injection_summary.csv"),
                   ("catalogue_checks.log", f"{OUT}/catalogue_checks.log")]:
    parts.append(f"### {name}\n" + open(path).read())
open(f"{CODE}/tables.txt", "w").write("\n".join(parts))
run_all = """#!/bin/sh
set -e
# from the project root; each step is single-threaded (env set inside scripts)
.venv/bin/python code/muse_flare/01_screen.py
.venv/bin/python code/muse_flare/02_inject.py
.venv/bin/python code/muse_flare/03_pixel_latent.py
.venv/bin/python code/muse_flare/04_catalogues.py
.venv/bin/python code/muse_flare/05_figures_summary.py
.venv/bin/python code/muse_flare/06_make_entry.py
"""
# staged copy lives under findings/code/<id>/run_all.sh; keep paths relative to project root as in source tree
open(f"{CODE}/run_all.sh", "w").write(run_all)

entry = r"""---
id: roman-pfac-stellar-flare-search-limits
name: 'Roman commissioning images: single-epoch stellar flare search of bright point sources in the PFAC deep field (program 1084), and its limits'
short_description: 'Flare search of 2,649 PFAC stars: 0 pixel-verified; 2 screen passers fail at pixels'
claim: 'A frozen single-epoch flare screen (isolated brightening with peak fractional excess >=0.30 at >=8 sigma including per-filter jitter, aperture excess >=0.15 and >=0.4 of the peak, single-point or decaying multi-point shape, and no positive wild (date,filter) cell) was applied to the wave-3 deepvar PFAC light curves (program 1084: 2,649 searchable stars, 328,018 points in the searched subset, 250 exposures over 12 nights 2026-10-01 to 2026-12-07, 66.7 d, five filters; deepvar ensemble corrections and per-filter jitter copied exactly). Real curves produce 8 peak events and 2 candidates at the frozen screen; a within-filter scramble produces 2 candidates and flux-inverted curves 201 (dip artefacts), so the screen passers are marginal catalogue outliers, not a flare population. Both real candidates fail pixel verification decisively: rid 61772 on 2026-12-06 in F087 (catalogue y=+1.94, z=111) has pixel aperture fraction -0.11 against a quiet baseline, and rid 134116 on 2026-12-01 in F129 (catalogue y=+0.35, z=14) has pixel fraction +0.007; the images do not brighten where the catalogue does. The mandatory latent-predecessor test passes for both (no bright predecessor within 6 px; estimated latent <=1e-7 of the excess for rid 61772 and no within-6-px predecessor source for rid 134116), so persistence does not explain them either: they are catalogue linkage artefacts. No stellar flare is claim-ready. Injections (150 per configuration into real constant-star times) recover the frozen screen for single-point flares of amplitude 0.5 in 95% of trials and 0.3 in 43%, and for decaying 2-3 point flares of peak amplitude 0.5-1.0 in 81-93%; with zero claim-ready events the 95% Poisson limit is a flare (amplitude >=0.5, single-point) in <0.12% of searched stars, i.e. <7.6e-7 per star-hour over 4.16e6 star-hours of span searched.'
claim_type: null-result
status: candidate
kind: stellar-flare-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-pfac-stellar-flare-search-limits/lc_candidates.png
    label: 'Light curves (fractional excess y per filter) of the 2 frozen-screen candidates. rid 61772 (top): the candidate point is circled at 2026-12-06; the same star has a +103% wild F087 cell on 2026-10-14. rid 134116 (bottom): candidate circled at 2026-12-01. Both fail pixel verification (titles).'
  - src: findings/assets/roman-pfac-stellar-flare-search-limits/stamp_rid61772_2026-12-06.png
    label: 'L2 cal stamps (9x9 px, background-subtracted) for rid 61772 peak exposure 2026-12-06 F087 (left), quiet baseline 2026-10-14 F087 (centre), and their difference (right). No brightening at the catalogue position.'
  - src: findings/assets/roman-pfac-stellar-flare-search-limits/stamp_rid134116_2026-12-01.png
    label: 'L2 cal stamps for rid 134116 peak exposure 2026-12-01 F129 (left), same-night baseline (centre), and difference (right). No brightening at the catalogue position.'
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
- label: Stars searched (frozen deepvar sample, reused read-only)
  value: 2,649 of 2,656 sample stars; 328,018 points in subset; 250 exposures, 12 nights, 66.7 d
  dim: 'AB 17-22 F158 point-like isolated stars; deepvar curves/jitter/offsets reused with sha256 in RULES.md; 195 further exposures in the 445-exposure index are not in this curve set'
- label: Real versus controls at the frozen screen
  value: 'real 8 peak events, 2 candidates; scrambled 10 peak, 2 candidates; inverted 244 peak, 201 candidates'
  dim: 'peak: y>=0.30 and z>=8; candidate adds isolation, shape, aperture, wild-cell and ensemble rules; identical screen on controls'
- label: Claim-ready after pixel + latent
  value: '0 of 2 (both fail pixel aperture fraction; both pass latent-predecessor)'
  dim: 'rid 61772 pixel frac -0.11 vs catalogue +1.94; rid 134116 +0.007 vs +0.35; latent <=1e-7 of excess or no predecessor within 6 px'
- label: Injection recovery (150 per configuration)
  value: 'single A=0.3: 43%; A=0.5: 95%; A=1.0: 95%; decay2 A=0.5/1.0: 91%/81%; decay3: 93%/82%'
  dim: 'injected into real times/errors of seeded constant stars; full frozen screen including wild-cell rule'
- label: 95% limits (0 claim-ready)
  value: 'fraction of stars with a >=0.5 single-point flare <0.12%; rate <7.6e-7 per star-hour (<0.0067 per star-year); A=0.3: <0.26%, <1.7e-6/star-hour'
  dim: 'Poisson <3.0 expected over 2,649 stars (4.16e6 star-hours of span) divided by injection efficiency; searched sample only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure Level-4 light curves reused read-only from the wave-3 deepvar aggregation in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No pixel-verified flare in 2,649 PFAC stars; 95% limit <0.12% of stars for amplitude >=0.5 single-point flares
  plot:
    mode: line
    x_label: Injected single-point amplitude A (fractional)
    y_label: Fraction passing the frozen screen (150 injections per point)
    y_ref: 0.5
    series:
    - label: "single-point"
      color: "#257de0"
      points:
      - [0.3, 0.433, 0.0]
      - [0.5, 0.947, 0.0]
      - [1.0, 0.953, 0.0]
    - label: "decay-3 (peak A)"
      color: "#e07b39"
      points:
      - [0.5, 0.927, 0.0]
      - [1.0, 0.82, 0.0]
reproduce:
  command: 'bash findings/code/roman-pfac-stellar-flare-search-limits/run_all.sh (from the project root; steps in order: findings/code/roman-pfac-stellar-flare-search-limits/01_screen.py real/scrambled/inverted, findings/code/roman-pfac-stellar-flare-search-limits/02_inject.py, findings/code/roman-pfac-stellar-flare-search-limits/03_pixel_latent.py, findings/code/roman-pfac-stellar-flare-search-limits/04_catalogues.py, findings/code/roman-pfac-stellar-flare-search-limits/05_figures_summary.py, findings/code/roman-pfac-stellar-flare-search-limits/06_make_entry.py; ranged L2 reads via findings/code/roman-pfac-stellar-flare-search-limits/calio.py; frozen rules bundled as findings/code/roman-pfac-stellar-flare-search-limits/RULES.md; tables findings/code/roman-pfac-stellar-flare-search-limits/tables.txt)'
  data_inputs: 'Read-only deepvar PFAC light curves, sample, coverage, ensemble-offset and jitter tables in this repository (sha256 in RULES.md); full 445-exposure program-1084 index for latent predecessors; public Roman bucket L2/L4 via ranged reads for the two candidates only; Skydex index in this repository'
---

## Evidence

Rules were frozen 2026-12-13T02:02Z before any flare screening (bundled as RULES.md): exact deepvar curve set reused read-only (2,649 searchable stars of the 2,656 frozen sample; 328,018 points on the searched subset), per-(star,filter) median normalisation with the 5 deepvar ensemble-offset cells >=2% divided out, per-filter jitter 1.26-1.66% added in quadrature, no image_flags cut. Flare screen: events are clusters (<=0.5 d gaps) of points with y>=0.15 at >=5 sigma; a candidate needs peak y>=0.30 at >=8 sigma, isolation (no neighbour within 0.5 d at y>=0.15), single-point or decaying multi-point shape, aperture (aper02) excess >=0.15 and >=0.4 of the peak, and no positive wild cell. Wild-cell rule (from deepvar): a candidate whose own (star,date,filter) cell has n>=2 points and median y>=+0.25 is an artefact by default. Claim-ready additionally requires whole-PSF pixel brightening at the catalogue position and the mandatory latent-predecessor test adapted from the transients2 latent check. This search is distinct from the published PR 636 flare census (LMC/M13/program-1092 high-cadence series) and from the deepvar sine (PR 754), BLS-eclipse (PR 849) and microlens (PR 850) searches on these curves, which are insensitive to isolated positive spikes by design. Two control implementations are disclosed: the first scramble permuted y and aper02 independently and was fixed to a joint permutation before any pixel work (real events identical, verified by diff); the pixel baseline selection was aligned to quiet points (|y|<0.05, same filter; same-detector baselines do not exist for these mosaic pointings, so the centroid-shift sub-test is recorded as n/a and the aperture fraction carries the verdict).

## Measured

- **Real versus controls (identical frozen screen).** Real: 8 peak events (y>=0.30, z>=8) in 5 stars; 2 pass all screen rules. Scrambled (within-filter joint permutation, seed 20261213): 10 peak events, 2 candidates. Inverted (y to -y): 244 peak events, 201 candidates in 170 stars — the dip/dropout artefact population dwarfs the brightening population. Of the 8 real peak events, 5 fail the aperture second way (aper02 excess negative while psf_flux claims a brightening), 1 is the documented wild cell of rid 61772 (2026-10-14 F087, cell median +1.03 over 12 points, also failing shape), and 2 reach pixel verification.
- **rid 61772, RA 264.14273, Dec 73.26974 — candidate 2026-12-06 F087, exposure r0108414001001001004_0001, detector 1, MJD 61380.845: catalogue y=+1.940, z=111.1, aper02 y=+6.69, single point, cell median -0.88 over the other 2 points that night.** Pixel: r=4 px aperture 226,429 nJy at the peak position versus 253,684 nJy at a quiet F087 baseline (2026-10-14, y=0.000): fraction -0.11, against +1.94 claimed (a same-night baseline in the first pixel run gave +0.007; both fail). Centroid offset from catalogue position 0.08 px. Latent: predecessors 5.7 and 11.2 min earlier on detector 1 have brightest within-6-px sources of AB 25.8 and none; estimated latent 0.021 nJy = 1.2e-7 of the 170,919 nJy catalogue excess — PASS/negligible. This rid is the deepvar/pfaceclipse/microlens wild-cell artefact star; the 2026-12-06 point is a catalogue linkage error, not a flare and not a latent.
- **rid 134116, RA 263.77965, Dec 73.20992 — candidate 2026-12-01 F129, exposure r0108413001001002004_0003, detector 17, MJD 61375.204: catalogue y=+0.346, z=14.0, aper02 y=+0.245, single point, cell median +0.183 (n=2, below the wild threshold).** Pixel: aperture 22,419 nJy at peak versus 22,274 nJy same-night baseline (fraction +0.007 against +0.346 claimed), centroid offset 0.13 px: FAIL. Latent: no source within 6 px in either predecessor catalogue (5.7 and 11.4 min earlier, detector 17); estimated latent 0 — PASS/negligible. This rid is also a deepvar diagnostic star with negative wild F158 cells in October.
- **Injections.** 150 seeded constant stars, real times/errors, full frozen screen: single-point amplitude 0.3 recovered 43% (65/150), 0.5 in 95% (142/150), 1.0 in 95% (143/150); decaying 2-point (peak A, then 0.5A) 91% at A=0.5 and 81% at A=1.0; decaying 3-point 93% and 82%. Failures at A=0.3 are mostly the frozen 0.30 peak cut applied to points whose baseline y is negative.
- **Catalogue checks (2026-12-13).** Skydex index (10 arcsec): rid 61772 coincides with mentions in the eclipse-BLS and microlens limits entries and a PFAC T-dwarf table row (0.02 arcsec) — table coincidences, not a flare identification; rid 134116 matches only a T-dwarf table row at 7.2 arcsec; the other peak-event stars have no match or only a 9 arcsec table row. VSX: on-disk bulge/LMC bycatch tables (368,556 rows, comment-aware parse) contain no PFAC-box rows, so there is no per-object VSX check for this field — recorded as not applicable, not as a non-match. SIMBAD: NOT CHECKED — the Harvard TAP control query (Sirius) returned HTTP 400 on 2026-12-13, so candidate queries were not trusted. Nothing has been sent to VSX, SIMBAD, TNS or MPC.

## Inferred

Zero claim-ready events gives 95% Poisson limits (<3.0 expected events in the searched sample, divided by injection efficiency): a single-point flare of amplitude >=0.5 in <0.12% of searched stars (<7.6e-7 per star-hour over 4.16e6 star-hours of per-star span; <0.0067 per star-year); amplitude 0.3 single-point <0.26% (<1.7e-6 per star-hour); decaying multi-point flares of peak 0.5-1.0 <0.12-0.14%. These are limits on the fraction of bright (AB 17-22), isolated PFAC point sources showing a detectable isolated brightening during the 12 sampled nights, not on the Galactic flare rate in general: the cadence (12 clustered nights in 66.7 d) means most real flares fall between sampled exposures, and the limits assume the pixel+latent stages pass true flares (injections measure only the catalogue screen). The dominant lesson is archival: of 8 catalogue brightenings above 30% in 328,018 points, 5 have no aperture signal, 1 is a whole wild cell, and the remaining 2 have no pixel signal — deepvar-curve psf_flux outliers at this level are linkage artefacts, while genuine dip artefacts (inverted control, 201) are two orders of magnitude more common.

## Confidence

High confidence that neither screen candidate is a stellar flare: both fail the pixel aperture test by more than an order of magnitude in fraction (claimed +1.94 and +0.35, measured -0.11 and +0.007), both stars have documented wild-cell histories on these same curves, and the scrambled control reproduces the candidate count exactly (2 vs 2). Moderate confidence in the rate limits, which rest on the measured screen efficiencies (81-95% at amplitude >=0.5) but not on pixel-stage efficiency (no true flare was available to measure it; whole-PSF criteria are conservative against cosmic rays). The latent passes are numerically decisive (predecessor fluxes give <=1e-7 of the excess, or no predecessor source within 6 px at all).

## Left out

- The 195 imaging exposures of the full 445-exposure program-1084 index not in the cached 250-exposure deepvar set; flares peaking between the 12 sampled nights; stars outside the frozen deepvar sample (AB<17 saturated, AB>22 faint, extended, crowded, or low coverage); prolonged or multiple-peaked brightenings failing the frozen shape/isolation rules (counted in the bundled event table, not claimed).
- Pixel verification was run only on the 2 screen candidates, as frozen; the 5 aperture-failing peak events and the wild-cell event were rejected at catalogue level. SIMBAD per-object checks were not performed (TAP control failed); VSX on-disk tables do not cover PFAC. Pixel stage used ranged L2 reads of the needed exposures only, nothing retained except the bundled stamps; latent predecessor catalogues were fetched in memory only.

## Open questions

- What produces the wrong psf_flux spikes at rid 61772 (2026-12-06) and rid 134116 (2026-12-01), where psf_flux and aper02 both claim a brightening but the image does not change? A per-cell source-linkage audit of the aggregated Level-4 table in those visits (the audit deepvar also requested for its wild cells) would settle whether these are mosaic-step mislinks between neighbouring detections.
- Would the 195 additional exposures in the full program-1084 index, searched at pixel level rather than catalogue level, find a genuine isolated flare in this field? The catalogue-level outlier population measured here (8 peak events, 0 pixel-confirmed) suggests pixel-level screening would be required.
"""
open(f"{DEST}/{ID}.md", "w").write(entry)
print("entry written", DEST)
