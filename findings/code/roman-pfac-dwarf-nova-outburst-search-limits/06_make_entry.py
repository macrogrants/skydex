"""Build the muse_cvnovae limits entry + tables bundle into skydex/muse_cvnovae/.
No local paths in the entry text. Threads=1 FIRST."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import shutil
import pandas as pd

ROOT = "."; OUT = f"{ROOT}/work/muse_cvnovae/results"; FIG = f"{ROOT}/work/muse_cvnovae/figs"
ID = "roman-pfac-dwarf-nova-outburst-search-limits"
DEST = f"{ROOT}/skydex/muse_cvnovae/{ID}"; CODE = f"{DEST}/code"
os.makedirs(CODE, exist_ok=True)
for f in ("lc_elevated_stars.png", "counts_real_controls.png", "stamp_rid61772_2026-10-14_diagnostic_wild.png"):
    shutil.copy(f"{FIG}/{f}", f"{DEST}/{f}")
for f in ("01_screen.py", "02_inject.py", "03_pixel_latent.py", "04_catalogues.py",
          "05_figures_summary.py", "06_make_entry.py", "calio.py", "cvlib.py"):
    txt = open(f"{ROOT}/code/muse_cvnovae/{f}").read().replace(ROOT, ".")
    open(f"{CODE}/{f}", "w").write(txt)
shutil.copy(f"{ROOT}/work/muse_cvnovae/RULES.md", f"{CODE}/RULES.md")

parts = []
for name, path in [("summary.txt", f"{OUT}/summary.txt"), ("runs_real.csv", f"{OUT}/runs_real.csv"),
                   ("elevated_points.csv", f"{OUT}/elevated_points.csv"),
                   ("pixel_check.csv", f"{OUT}/pixel_check.csv"), ("latent_check.csv", f"{OUT}/latent_check.csv"),
                   ("injection_summary.csv", f"{OUT}/injection_summary.csv"),
                   ("catalogue_checks.log", f"{OUT}/catalogue_checks.log")]:
    parts.append(f"### {name}\n" + open(path).read().replace(ROOT, "."))
open(f"{CODE}/tables.txt", "w").write("\n".join(parts))
run_all = """#!/bin/sh
set -e
# from the project root; each step is single-threaded (env set inside scripts)
.venv/bin/python code/muse_cvnovae/01_screen.py
.venv/bin/python code/muse_cvnovae/02_inject.py
.venv/bin/python code/muse_cvnovae/03_pixel_latent.py
.venv/bin/python code/muse_cvnovae/04_catalogues.py
.venv/bin/python code/muse_cvnovae/05_figures_summary.py
.venv/bin/python code/muse_cvnovae/06_make_entry.py
"""
open(f"{CODE}/run_all.sh", "w").write(run_all)

entry = r"""---
id: roman-pfac-dwarf-nova-outburst-search-limits
name: 'Roman commissioning images: dwarf-nova-like outburst search of bright point sources in the PFAC deep field (program 1084), and its limits'
short_description: 'Outburst search of 2,649 PFAC stars: 0 claim-ready; only sustained run is a wild cell failing pixels'
claim: 'A frozen sustained-brightening screen (run of >=3 consecutive points at >=30% above the per-filter median at >=6 sigma including per-filter jitter, spanning >=3 h for the claim-ready Tier A or >=2 h for the separate single-night Tier B, peak >=50% for Tier A, aperture excess at the peak and at >=2 points, >=2 filters or >=2 nights for Tier A, no whole-cell wild (date,filter) shift, no dedupe rid) was applied to the wave-3 deepvar PFAC light curves (program 1084: 2,649 searchable stars, 328,018 points in the searched subset, 250 exposures over 12 nights 2026-10-01 to 2026-12-07, 66.7 d, five filters; deepvar ensemble corrections and per-filter jitter copied exactly). Real curves contain only 14 elevated points (y>=0.30, z>=6) in 5 stars and only 2 runs of >=2 consecutive elevated points, both the documented positive wild cell of rid 61772 on 2026-10-14 in F087 (cell median +1.03 over 12 points, spans 0.09-0.18 h), which is wild-vetoed and dedupe-excluded by the frozen rules. A within-filter scramble likewise gives 0 Tier-A/B runs (2 wild runs), while flux-inverted curves give 305 elevated points, 32 runs and 1 Tier-A run (rid 72628, a dedupe rid built from negative wild cells), so symmetric sustained brightenings do not exceed the artefact controls. A dated diagnostic amendment pixel-checked the two wild runs per exposure: catalogue y=+2.06 to +2.14 against pixel aperture fractions -0.033 to +0.016, i.e. the image does not brighten where the catalogue does; the mandatory latent-predecessor test passes negligibly (at most 1.7e-4 of the excess). No dwarf-nova-like outburst is claim-ready in either tier and no star recurs. Injections (150 per configuration into real constant-star times) recover Tier A for a two-night box outburst of amplitude 0.5 in 99% of trials and for a one-night box of amplitude 1.0 in 59% (70% for Tier A or B); with zero claim-ready events the 95% Poisson limit is a two-night, amplitude >=0.5 outburst in <0.12% of searched stars, i.e. <7.3e-7 per star-hour over 4.16e6 star-hours of span searched.'
claim_type: null-result
status: candidate
kind: dwarf-nova-outburst-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-pfac-dwarf-nova-outburst-search-limits/lc_elevated_stars.png
    label: 'Light curves (fractional excess y per filter) of the only 5 stars with any elevated point (y>=0.30 at >=6 sigma). rid 61772 (top) has the 2026-10-14 F087 wild cell near y=+2.1 and the 2026-12-06 single point near y=+1.9 known from the flare search; the other stars have 1-3 isolated points each and no sustained run.'
  - src: findings/assets/roman-pfac-dwarf-nova-outburst-search-limits/counts_real_controls.png
    label: 'Real versus control counts at the frozen screen (log scale): elevated points, runs of >=2 consecutive elevated points, and Tier-A+B screen passes. Real and scrambled both give 0 screen passes; inverted (dips) gives one Tier-A pass in a dedupe rid.'
  - src: findings/assets/roman-pfac-dwarf-nova-outburst-search-limits/stamp_rid61772_2026-10-14_diagnostic_wild.png
    label: 'Diagnostic L2 cal stamps (9x9 px, background-subtracted) for the rid 61772 wild-cell run peak exposure on 2026-10-14 in F087 (left), quiet same-filter baseline exposure that night (centre), and their difference (right). The catalogue claims y=+2.14; the pixel aperture fraction is -0.03.'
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
  dim: 'AB 17-22 F158 point-like isolated stars; deepvar curves/jitter/offsets reused with sha256 recorded; 195 further exposures in the 445-exposure index are not in this curve set'
- label: Real versus controls at the frozen screen
  value: 'real 14 elevated points, 2 runs, 0 Tier A/B; scrambled 15, 2, 0; inverted 305, 32, 1 Tier A (dedupe rid 72628)'
  dim: 'elevated = y>=0.30 at >=6 sigma; run = >=2 consecutive elevated points; Tier A adds >=3 points, >=3 h span, peak >=0.50, >=2 filters or >=2 nights, aperture and veto rules; identical screen on controls'
- label: Claim-ready after screen + pixel + latent
  value: '0 in Tier A and 0 in Tier B; no recurrence (no star has 2 screen runs)'
  dim: 'the only real runs (rid 61772, 2026-10-14 F087 wild cell) are wild-vetoed and dedupe-excluded, span 0.09-0.18 h, and fail the diagnostic pixel test (fraction -0.03..+0.02 vs catalogue +2.1); latent <=1.7e-4 of excess'
- label: Injection recovery (150 per configuration)
  value: 'box 2-night A=0.5 Tier A 99%, A=1.0 100%; box 1-night A=0.5 Tier A 54% (68% A+B), A=1.0 59% (70%); Gaussian sigma 0.5 d A=1.0 Tier A 68%; sigma 1 d 80%'
  dim: 'box/Gaussian outbursts injected in y-space into real times of seeded constant stars; identical frozen screen including wild-cell rule; per-filter medians not recomputed (stated approximation)'
- label: 95% limits (0 claim-ready)
  value: 'two-night A>=0.5 outburst in <0.12% of stars (<7.3e-7/star-hour, <0.0064/star-year); one-night A=1.0 Tier A <0.20% (<1.2e-6/star-hour); Gaussian sigma 1 d A=1.0 Tier A <0.15%'
  dim: 'Poisson <3.0 expected over 2,649 stars (4.16e6 star-hours of span) divided by injection efficiency; searched sample only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure Level-4 light curves reused read-only from the wave-3 deepvar aggregation in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No claim-ready dwarf-nova-like outburst in 2,649 PFAC stars; 95% limit <0.12% of stars for a two-night amplitude >=0.5 outburst
  plot:
    mode: line
    x_label: Injected outburst amplitude A (fractional, above per-filter median)
    y_label: Fraction passing Tier A (150 injections per point)
    y_ref: 0.5
    series:
    - label: "two-night box"
      color: "#257de0"
      points:
      - [0.5, 0.987, 0.0]
      - [1.0, 1.0, 0.0]
    - label: "one-night box"
      color: "#e07b39"
      points:
      - [0.3, 0.0, 0.0]
      - [0.5, 0.54, 0.0]
      - [1.0, 0.593, 0.0]
    - label: "Gaussian sigma 1 d"
      color: "#3aa655"
      points:
      - [1.0, 0.8, 0.0]
reproduce:
  command: 'bash findings/code/roman-pfac-dwarf-nova-outburst-search-limits/run_all.sh (from the project root; steps in order: findings/code/roman-pfac-dwarf-nova-outburst-search-limits/01_screen.py real/scrambled/inverted, findings/code/roman-pfac-dwarf-nova-outburst-search-limits/02_inject.py, findings/code/roman-pfac-dwarf-nova-outburst-search-limits/03_pixel_latent.py, findings/code/roman-pfac-dwarf-nova-outburst-search-limits/04_catalogues.py, findings/code/roman-pfac-dwarf-nova-outburst-search-limits/05_figures_summary.py, findings/code/roman-pfac-dwarf-nova-outburst-search-limits/06_make_entry.py; ranged L2 reads via findings/code/roman-pfac-dwarf-nova-outburst-search-limits/calio.py; screen logic in findings/code/roman-pfac-dwarf-nova-outburst-search-limits/cvlib.py; frozen rules bundled as findings/code/roman-pfac-dwarf-nova-outburst-search-limits/RULES.md; tables findings/code/roman-pfac-dwarf-nova-outburst-search-limits/tables.txt)'
  data_inputs: 'Read-only deepvar PFAC light curves, sample, coverage, ensemble-offset and jitter tables in this repository (sha256 recorded in RULES.md); full 445-exposure program-1084 index for latent predecessors; public Roman bucket L2/L4 via ranged reads for the two diagnostic wild runs only; Skydex index in this repository'
---

## Evidence

Rules were frozen 2026-12-13T14:04Z before any outburst screening (bundled as RULES.md): exact deepvar curve set reused read-only (2,649 searchable stars of the 2,656 frozen sample; 328,018 points on the searched subset), per-(star,filter) median normalisation with the 5 deepvar ensemble-offset cells >=2% divided out, per-filter jitter 1.26-1.66% added in quadrature, no image_flags cut. Visit cadence (epoch inventory, seen before freezing): each sampled night spans ~1-7 h in sequential filter blocks, so a >=2-3 h sustained span within one night is observable. Frozen screen: an elevated point has y>=0.30 at >=6 sigma; a run is a maximal sequence of consecutive elevated points. Tier A (claim-ready) requires >=3 such points spanning >=3 h, peak y>=0.50 at >=8 sigma, median elevated y>=0.35, >=2 filters or >=2 sampled nights, at most 3 sampled nights, aperture excess at the peak and at >=2 points, and no wild-cell or ensemble veto. Tier B (single-night/single-filter, reported separately, never claim-ready) requires >=3 points spanning >=2 h, peak y>=0.30 at >=8 sigma, median elevated y>=0.30 and peak aperture excess. A run confined to one (date,filter) cell with n>=2 and cell median y>=+0.25 is wild-vetoed (the deepvar wild-cell artefact pattern), as is any run touching the frozen positive wild-cell exclusion (rid 61772, 2026-10-14, F087, cell median +1.03, n=12). Claim-ready additionally requires per-exposure whole-PSF pixel brightening (up to 3 elevated exposures: peak, first, last; peak and >=2 measured must pass) and the mandatory latent-predecessor test adapted from the transients2 latent check. Dedupe-excluded rids (deepvar diagnostics, muse_flare rid 61772/134116, pfaceclipse and microlens passers) can never be claimed new here. This search is distinct from muse_flare (single-epoch spikes; both its candidates falsified at pixels), the deepvar sine search, the PFAC BLS-eclipse and microlens searches on the same curves, and the published LMC/M13 flare census, none of which tests sustained 1-3-night brightenings. A dated amendment added after the screen and before any pixel work pixel-checks the only two real runs diagnostically; the amendment cannot promote them (wild-cell veto and dedupe stand regardless).

## Measured

- **Real versus controls (identical frozen screen, seed 20261213).** Real: 14 elevated points in 5 stars; 2 runs with >=2 consecutive elevated points; 0 Tier-A and 0 Tier-B passes before or after vetoes. Scrambled (joint within-filter permutation of y and aper02): 15 elevated points, 2 runs, 0 passes. Inverted (y to -y, sustained dips): 305 elevated points, 32 runs, 1 Tier-A run — rid 72628, a dedupe rid whose inverted run stitches three negative wild F184 cells (2026-10-10/14/29) into a 455 h span; it is a control artefact, not a candidate, and shows that multi-night Tier-A-shaped patterns exist in the dip population while the brightening population has none. No star has 2 screen runs, so the recurrence flag is false for every star.
- **The 5 stars with any elevated point.** rid 61772 (RA 264.14273, Dec 73.26974): 7 elevated points, the only >=2-point runs in the sample (2026-10-14 F087 wild cell, catalogue y=+2.06..+2.14 in 5 points split into runs of 2 and 3 spanning 0.09 and 0.18 h, cell median +1.03 n=12) plus the 2026-12-06 single point (y=+1.94) already falsified by muse_flare. Diagnostic pixel check (amendment): 5 elevated exposures measured against same-filter quiet baselines give aperture fractions +0.016, +0.006, -0.032, -0.023, -0.033 against catalogue y=+2.06..+2.14 — FAIL by two orders of magnitude; the star does not brighten on the image, confirming a catalogue linkage artefact for this cell as well. Latent: brightest predecessor within 6 px is AB 17.8 at back-1 on two exposures and fainter or absent elsewhere; estimated latent at most 32.5 nJy = 1.7e-4 of the excess — PASS/negligible. rid 134116 (RA 263.77965, Dec 73.20992, dedupe): 3 isolated elevated points on 2026-10-10 (y=+0.77), 2026-10-14 and 2026-12-01 (y=+0.35), never consecutive, all previously failing aperture or pixel tests. rid 72596 (RA 263.29519, Dec 73.14887): 1 point, y=+0.32 on 2026-10-03, aperture excess negative in muse_flare. rid 89205 (RA 262.87650, Dec 73.12253): 1 point, y=+0.44 on 2026-12-01 (plus a sub-threshold companion), aperture excess negative in muse_flare. rid 140633 (RA 263.20692, Dec 73.21176): 2 isolated single points on 2026-10-03 (y=+0.34) and 2026-10-07 (y=+0.54), aperture excess negative in muse_flare. None of these is a sustained run, so under the frozen rules none reaches pixel verification as a candidate; rid 61772/134116 are in any case never claimable here (sec.8 dedupe).
- **Injections.** 150 seeded constant stars (MAD scatter <0.05; in fact all 2,649 stars qualify), real times, y-space injection, identical screen: one-night box amplitude 0.3 passes Tier A+B in 10% (Tier A 0%, mostly the frozen 0.30 elevated threshold); 0.5 in 68% (Tier A 54%); 1.0 in 70% (Tier A 59%). Two-night box: 0.5 in 99% (Tier A 99%), 1.0 in 100%. Gaussian sigma 0.5 d at A=1.0: 81% (Tier A 68%); sigma 1.0 d: 97% (Tier A 80%). One-night boxes confined to a single filter block are often wild-vetoed by design (whole-cell shift), which is part of the measured Tier-A efficiency and is stated, not hidden.
- **Catalogue checks (2026-12-13).** Skydex index (match.py, 10 and 2 arcsec): rid 61772 coincides with mentions in the eclipse-BLS and microlens limits entries and a PFAC T-dwarf table row; rid 134116 matches only a T-dwarf table row at 7.2 arcsec (none within 2 arcsec); rid 89205 has a 9.1 arcsec T-dwarf table row (none within 2 arcsec); rid 72596 and rid 140633 have no match at either radius. VSX: on-disk bycatch tables (bulge/LMC/M13) do not cover the PFAC field — NOT CHECKED, not a non-match. SIMBAD: NOT CHECKED — the Harvard TAP control query (Sirius cone) returned HTTP 400 on 2026-12-13, so no cone result was trusted. Nothing has been sent to VSX, SIMBAD, TNS or MPC.

## Inferred

Zero claim-ready events gives 95% Poisson limits (<3.0 expected events in the searched sample, divided by Tier-A injection efficiency): a two-night box outburst of amplitude >=0.5 in <0.12% of searched stars (<7.3e-7 per star-hour over 4.16e6 star-hours; <0.0064 per star-year); a one-night box of amplitude 1.0 in <0.20% at Tier A (<1.2e-6/star-hour) or <0.17% at Tier A+B; a Gaussian (sigma 1 d) peak of amplitude 1.0 in <0.15% at Tier A. These are limits on bright (AB 17-22), isolated PFAC point sources showing a >=30%-sustained, >=2 h brightening during the 12 sampled nights spread over 66.7 d — a dwarf nova with a 1-3-night plateau that peaks between sampled nights is invisible to this cadence regardless of amplitude, and the limits assume the pixel/latent stages would pass true outbursts (injections measure the catalogue screen only; the one available diagnostic shows the pixel stage decisively rejects catalogue artefacts). The dominant measured fact is the asymmetry: sustained dips (inverted control, 305 elevated points, negative wild cells in deepvar diagnostics) outnumber sustained brightenings (14 points, 1 wild cell) by more than twenty to one on these curves.

## Confidence

High confidence that there is no claim-ready dwarf-nova-like outburst in this sample under the frozen definition: the real elevated population is 14 points in 5 stars, only one star has any consecutive run, that run is the documented wild cell at spans of 0.09-0.18 h (two orders of magnitude below the 3 h Tier-A floor), it is dedupe-excluded, and its diagnostic pixel fractions (-0.03..+0.02 vs catalogue +2.1) exclude a real brightening on those exposures. Moderate confidence in the rate limits, which rest on measured screen efficiencies (59-100% at amplitude >=0.5 for the stated shapes) but not on pixel-stage efficiency for true outbursts (no true case exists to measure it; the whole-PSF criteria are conservative against cosmic rays). Latent results are numerically negligible (<=1.7e-4 of excess) for the only vetted exposures.

## Left out

- The 195 imaging exposures of the full 445-exposure program-1084 index not in the cached 250-exposure deepvar set; outbursts peaking between the 12 sampled nights or lasting less than 2-3 h at >=30% (the muse_flare single-spike domain, also empty of verified events); brightenings below 30% sustained or below 50% peak for Tier A (tabulated only if >=30% points occur); stars outside the frozen deepvar sample (AB<17 saturated, AB>22 faint, extended, crowded, low coverage); runs over >3 sampled nights (flagged long_run, none occur in real data). Tier-B passes: none occur, so there is no single-night tentative list to report.
- Pixel verification was triggered by the frozen screen for nobody; the dated diagnostic amendment pixel-checked only the 2 wild runs of rid 61772 (5 exposures) with ranged L2 reads, nothing retained except the bundled stamp; latent predecessor catalogues were fetched in memory only. SIMBAD/VSX per-object checks were not performed (control failed / no PFAC coverage on disk), recorded as NOT CHECKED.

## Open questions

- What linkage error manufactures the rid 61772 2026-10-14 F087 cell (catalogue y about +2.1 in most of 12 points, aperture y about +9.5, pixel fraction about 0)? A per-cell source-linkage audit of the aggregated Level-4 table in that visit — the same audit the deepvar and flare searches requested for their wild cells — would settle whether these are mosaic-step mislinks between neighbouring detections, and whether the negative wild cells that dominate the inverted control share the mechanism.
- Would the 195 additional exposures in the full program-1084 index reveal a sustained outburst that the 250-exposure curve set misses? The measured outlier census (14 elevated points in 328,018 on the cached set, 0 sustained outside one wild cell) suggests any such object would still need pixel-level confirmation, since catalogue psf_flux at these amplitudes is demonstrably disconnected from the images on the one cell tested.
"""
open(f"{DEST}/{ID}.md", "w").write(entry)
print("entry written", DEST)
