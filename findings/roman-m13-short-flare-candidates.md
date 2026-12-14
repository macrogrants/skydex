---
id: roman-m13-short-flare-candidates
name: 'Roman commissioning images: ultra-short one- and two-exposure brightenings in M13 program 1055 F146 series'
short_description: 'M13 F146 1-2 exposure flare slice: 7 UNKNOWN candidate(s) pass screen, pixel PSF-growth and latent tests'
claim: 'A frozen search (RULES frozen 2026-12-13 before screening) for maximal one- and two-exposure brightenings (run at 2.5 sigma of length exactly 1 or 2; L=1 needs z>=10 and r>=0.06, L=2 needs min z>=5, max z>=8, max r>=0.04; per-exposure systematics floors sexp<=1.5 and magnitude-binned sigma-floor z>=4-5; simultaneity and aperture second-way cuts) was applied with PR636-identical detrending to M13 program 1055 F146 series (720 exposures 2026-10-02 plus 728 exposures 2026-11-04/05, 36 detector-date sets, 371982 quality star-set curves, 6.380e+06 star-hours). This slice is disjoint from PR636 roman-commissioning-stellar-flare-candidates, which required runs of at least three exposures. Counts: real screen/after-simultaneity/stageB 146085/2236/374 (L1 365, L2 9); inverted 113056/2790/531; scrambled 146506/2149/369. Pixel PSF-growth vetting (capped at 24, cosmic-ray rejection by peak-pixel share and aperture growth on the excess image) plus the latent-predecessor test leave 7 UNKNOWN candidate(s) with no Gaia DR4 variable counterpart, no SIMBAD hit within 5 arcsec and no Skydex match within 5 arcsec: sid 2703 RA 250.785424 Dec 36.217932 wfi07 date 0 L=1 Gaia NO_DR4_COUNTERPART SIMBAD NO_HIT; sid 2545 RA 250.691854 Dec 36.393506 wfi08 date 0 L=1 Gaia NO_DR4_COUNTERPART SIMBAD NO_HIT; sid 1226 RA 250.741590 Dec 36.508234 wfi09 date 0 L=1 Gaia NO_DR4_COUNTERPART SIMBAD NO_HIT; sid 1787 RA 250.824390 Dec 36.529575 wfi09 date 0 L=1 Gaia NO_DR4_COUNTERPART SIMBAD NO_HIT; sid 5667 RA 250.406360 Dec 36.667539 wfi12 date 1 L=1 Gaia NO_DR4_VARI SIMBAD NO_HIT; sid 1345 RA 250.087915 Dec 36.324761 wfi13 date 0 L=1 Gaia NO_DR4_COUNTERPART SIMBAD NO_HIT; sid 4921 RA 250.096030 Dec 36.508096 wfi15 date 0 L=1 Gaia NO_DR4_COUNTERPART SIMBAD NO_HIT. No flare claim is made for any event failing pixel PASS. Injections: A=0.05 th=0.5 recB=0.00 (L1 0.00, L2 0.00, run>=3 0.05); A=0.05 th=1 recB=0.00 (L1 0.00, L2 0.00, run>=3 0.05); A=0.05 th=2 recB=0.00 (L1 0.00, L2 0.00, run>=3 0.11); A=0.15 th=0.5 recB=0.04 (L1 0.02, L2 0.02, run>=3 0.10); A=0.15 th=1 recB=0.06 (L1 0.00, L2 0.06, run>=3 0.26); A=0.15 th=2 recB=0.01 (L1 0.00, L2 0.01, run>=3 0.52); A=0.5 th=0.5 recB=0.11 (L1 0.02, L2 0.09, run>=3 0.46); A=0.5 th=1 recB=0.05 (L1 0.01, L2 0.05, run>=3 0.70); A=0.5 th=2 recB=0.01 (L1 0.00, L2 0.01, run>=3 0.87)'
claim_type: new discovery
status: candidate
kind: stellar-flare-candidates
batch_count: 7
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-m13-short-flare-candidates/counts.png
  figure_caption: 'Real vs inverted vs scrambled screen counts by stage (log scale); staged files: counts.png, efficiency.png, stamp_sid1226_wfi09_d0_j147.png, stamp_sid1345_wfi13_d0_j222.png, stamp_sid1787_wfi09_d0_j27.png, stamp_sid2545_wfi08_d0_j428.png, stamp_sid2703_wfi07_d0_j235.png, stamp_sid4921_wfi15_d0_j124.png, stamp_sid5667_wfi12_d1_j566.png'
  cutouts:
  - src: findings/assets/roman-m13-short-flare-candidates/stamp_sid2703_wfi07_d0_j235.png
    label: 'Pixel stamps (event, baseline and excess) for stamp_sid2703_wfi07_d0_j235.png; see tables.txt for the per-exposure PSF-growth numbers'
  - src: findings/assets/roman-m13-short-flare-candidates/stamp_sid2545_wfi08_d0_j428.png
    label: 'Pixel stamps (event, baseline and excess) for stamp_sid2545_wfi08_d0_j428.png; see tables.txt for the per-exposure PSF-growth numbers'
  - src: findings/assets/roman-m13-short-flare-candidates/stamp_sid1226_wfi09_d0_j147.png
    label: 'Pixel stamps (event, baseline and excess) for stamp_sid1226_wfi09_d0_j147.png; see tables.txt for the per-exposure PSF-growth numbers'
  - src: findings/assets/roman-m13-short-flare-candidates/stamp_sid1787_wfi09_d0_j27.png
    label: 'Pixel stamps (event, baseline and excess) for stamp_sid1787_wfi09_d0_j27.png; see tables.txt for the per-exposure PSF-growth numbers'
  - src: findings/assets/roman-m13-short-flare-candidates/stamp_sid5667_wfi12_d1_j566.png
    label: 'Pixel stamps (event, baseline and excess) for stamp_sid5667_wfi12_d1_j566.png; see tables.txt for the per-exposure PSF-growth numbers'
  - src: findings/assets/roman-m13-short-flare-candidates/stamp_sid1345_wfi13_d0_j222.png
    label: 'Pixel stamps (event, baseline and excess) for stamp_sid1345_wfi13_d0_j222.png; see tables.txt for the per-exposure PSF-growth numbers'
  - src: findings/assets/roman-m13-short-flare-candidates/stamp_sid4921_wfi15_d0_j124.png
    label: 'Pixel stamps (event, baseline and excess) for stamp_sid4921_wfi15_d0_j124.png; see tables.txt for the per-exposure PSF-growth numbers'
  crosshair: false
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055 (M13 F146, 2026-10-02 and 2026-11-04/05)
- sid 2703 RA 250.785424 Dec 36.217932 (wfi07 date 0)
- sid 2545 RA 250.691854 Dec 36.393506 (wfi08 date 0)
- sid 1226 RA 250.741590 Dec 36.508234 (wfi09 date 0)
- sid 1787 RA 250.824390 Dec 36.529575 (wfi09 date 0)
- sid 5667 RA 250.406360 Dec 36.667539 (wfi12 date 1)
- sid 1345 RA 250.087915 Dec 36.324761 (wfi13 date 0)
- sid 4921 RA 250.096030 Dec 36.508096 (wfi15 date 0)
summary_rows:
- label: Searched
  value: '371982 quality star-set curves, 36 sets, 26064 exposures summed over sets, 6.380e+06 star-hours'
  dim: 'PR636-identical detrending; quality cuts and floors in RULES sections 1-2'
- label: Real vs controls
  value: 'real screen/after-simultaneity/stageB 146085/2236/374 (L1 365, L2 9); inverted 113056/2790/531; scrambled 146506/2149/369'
  dim: 'identical frozen screen for real, inverted and scrambled modes'
- label: Pixel and latent
  value: 'capped pixel vetting of up to 24 stageB passers; 7 pixel PASS; UNKNOWN=7'
  dim: 'PSF-growth cosmic-ray rejection on L2 excess images; latent predecessor test sec.5'
- label: Injections
  value: 'A=0.05 th=0.5 recB=0.00 (L1 0.00, L2 0.00, run>=3 0.05); A=0.05 th=1 recB=0.00 (L1 0.00, L2 0.00, run>=3 0.05); A=0.05 th=2 recB=0.00 (L1 0.00, L2 0.00, run>=3 0.11); A=0.15 th=0.5 recB=0.04 (L1 0.02, L2 0.02, run>=3 0.10); A=0.15 th=1 recB=0.06 (L1 0.00, L2 0.06, run>=3 0.26); A=0.15 th=2 recB=0.01 (L1 0.00, L2 0.01, run>=3 0.52); A=0.5 th=0.5 recB=0.11 (L1 0.02, L2 0.09, run>=3 0.46); A=0.5 th=1 recB=0.05 (L1 0.01, L2 0.05, run>=3 0.70); A=0.5 th=2 recB=0.01 (L1 0.00, L2 0.01, run>=3 0.87)'
  dim: 'Davenport templates into raw fluxes, wfi01/02/03/10 x 2 dates; run>=3 injections are PR636-domain'
- label: UNKNOWN-OBJECTS
  value: '7 unknown(s); see tables.txt dispositions for Gaia DR4, SIMBAD, Skydex and PR636 dedupe'
  dim: 'headline table in tables.txt; no claim without pixel PASS'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13); data processed and served by the Roman Science Operations Center at STScI (MAST). Light-curve matrices and detrending reused read-only from the earlier M13/flare searches in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: 'bash findings/code/roman-m13-short-flare-candidates/run_all.sh (steps in order: findings/code/roman-m13-short-flare-candidates/00_gated_run.py, findings/code/roman-m13-short-flare-candidates/01_screen.py, findings/code/roman-m13-short-flare-candidates/02_inject.py, findings/code/roman-m13-short-flare-candidates/03_pixel_latent.py, findings/code/roman-m13-short-flare-candidates/04_catalogues.py, findings/code/roman-m13-short-flare-candidates/05_summary.py, findings/code/roman-m13-short-flare-candidates/06_make_entry.py, findings/code/roman-m13-short-flare-candidates/RULES.md, findings/code/roman-m13-short-flare-candidates/run_all.sh, findings/code/roman-m13-short-flare-candidates/tables.txt, findings/assets/roman-m13-short-flare-candidates/counts.png, findings/assets/roman-m13-short-flare-candidates/efficiency.png, findings/assets/roman-m13-short-flare-candidates/stamp_sid1226_wfi09_d0_j147.png, findings/assets/roman-m13-short-flare-candidates/stamp_sid1345_wfi13_d0_j222.png, findings/assets/roman-m13-short-flare-candidates/stamp_sid1787_wfi09_d0_j27.png, findings/assets/roman-m13-short-flare-candidates/stamp_sid2545_wfi08_d0_j428.png, findings/assets/roman-m13-short-flare-candidates/stamp_sid2703_wfi07_d0_j235.png, findings/assets/roman-m13-short-flare-candidates/stamp_sid4921_wfi15_d0_j124.png, findings/assets/roman-m13-short-flare-candidates/stamp_sid5667_wfi12_d1_j566.png; large per-set event tables are rebuilt by 01_screen.py and are not bundled; bundled tables in findings/code/roman-m13-short-flare-candidates/tables.txt)'
  data_inputs: 'Read-only M13 1055 F146 light-curve matrices and PR636 detrending (code/flare, code/exoplanet/tlib.py, code/m13); public Roman bucket L2/L4 ranged reads for pixel candidates only; Gaia DR4 M13 cone caches from muse_gaiadr4m13 (read-only reuse); Skydex index in this repository'
---

## Evidence

Rules frozen 2026-12-13 before screening (bundled RULES.md). Novelty: PR636 roman-commissioning-stellar-flare-candidates searched these same M13 F146 series (720 plus 728 exposures) with a Davenport matched filter requiring at least three-point runs, so maximal one- and two-exposure runs are the disjoint slice searched here; LMC/PFAC/1007/1043/1061 flare searches cover other fields. Per-exposure systematics floors (sexp at most 1.5 and a magnitude-binned sigma floor) are applied in the screen. Cosmic rays are the stated background for single exposures and are rejected at pixel level by PSF-growth vetting on L2 excess images (peak-pixel share and r=3 to r=1 growth), capped at 24 vetted passers; the latent-predecessor test is applied to every vetted candidate. Event-exposure DQ jump counts in the 2-pixel core are tabulated for every vetted candidate (the UNKNOWNs have 3 to 8 jump-flagged core pixels in the event exposure against 0 in baseline); jump counts were recorded but not gated in the frozen rules, so a cosmic-ray origin is not excluded for these single-exposure candidates, and the real stage-B count is comparable to the scrambled control, so no population excess is claimed.

## Measured

- Counts by stage (screen / after simultaneity / after aperture): real 146085/2236/374 (L1 365, L2 9); inverted 113056/2790/531; scrambled 146506/2149/369.
- Injections (stage-B recovery): A=0.05 th=0.5 recB=0.00 (L1 0.00, L2 0.00, run>=3 0.05); A=0.05 th=1 recB=0.00 (L1 0.00, L2 0.00, run>=3 0.05); A=0.05 th=2 recB=0.00 (L1 0.00, L2 0.00, run>=3 0.11); A=0.15 th=0.5 recB=0.04 (L1 0.02, L2 0.02, run>=3 0.10); A=0.15 th=1 recB=0.06 (L1 0.00, L2 0.06, run>=3 0.26); A=0.15 th=2 recB=0.01 (L1 0.00, L2 0.01, run>=3 0.52); A=0.5 th=0.5 recB=0.11 (L1 0.02, L2 0.09, run>=3 0.46); A=0.5 th=1 recB=0.05 (L1 0.01, L2 0.05, run>=3 0.70); A=0.5 th=2 recB=0.01 (L1 0.00, L2 0.01, run>=3 0.87)
- Pixel, latent, Gaia DR4, SIMBAD, Skydex and PR636-dedupe dispositions for every vetted finalist, and the headline UNKNOWN-OBJECTS table, are in the bundled tables file named in the reproduce block.

## Inferred

Candidates listed as UNKNOWN pass every frozen gate including pixel PASS and latent PASS; they are candidates, not confirmed flares.

## Confidence

Per-candidate pixel and latent numbers are in the bundled tables file; single-filter (F146) candidates throughout, so no colour confirmation exists.

## Left out

- Runs of three or more points (PR636 domain), stars failing the frozen quality cuts, and stage-B passers beyond the capped 24 pixel-vetted set (truncation counted in the tables file).
- Catalogue checks that failed are recorded as not checked in the tables file (SIMBAD/Gaia canaries there). Nothing sent to TNS, MPC, VSX or GCN.

## Open questions

- Whether the surviving ultra-short events are dominated by cosmic-ray plus persistence artefacts, correlated detrending noise, or genuine sub-two-minute flares; the pixel growth numbers in the tables file carry the per-candidate evidence.
