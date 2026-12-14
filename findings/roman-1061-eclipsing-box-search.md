---
id: roman-1061-eclipsing-box-search
name: 'Roman program 1061: eclipsing box (BLS) search, five imaging filters'
short_description: '1061 BLS eclipsing-box search: 5982 searched, 2 PASS, 2 headline unknowns'
claim: 'In Roman program 1061 (Abell 3128 field; five sequential imaging blocks F213/F062/F106/F158/F146 on 2026-10-26/27, total span 0.282 d), a frozen binned box-least-squares search (frequencies 3.5-80 per day, duration fractions 0.02/0.06/0.12, per-filter means plus a common faintward box depth in mag) over 5982 point-like sources with per-exposure L4 detections in all five filters finds 28 pre-screen passers (exact depth>=0.15 mag, delta-chi2>=40, depth significance>=5 sigma, >=3 in-eclipse points in >=2 filters over >=2 cycles; 0 further objects pass except the cycle count and are labelled single-epoch near-misses). Within-filter scrambled controls (200 full-grid scrambles per passer, p_emp<=0.01) plus leave-one-out leave 2 PASS; the global scrambled control passes 11 of 2000. 2 PASS objects have no Gaia DR4 vari_summary match within 2 arcsec and no Skydex match within 5 arcsec (pre-pixel UNKNOWN); after capped pixel vetting (6 objects, in/out-of-eclipse L2 stamps) the headline UNKNOWN table lists 2 box-eclipse candidates. Periods are alias families only - the 0.282 d baseline of five sequential filter blocks cannot uniquely resolve a period, and alias families are listed per row. No eclipsing-binary claim is made beyond the frozen gates. Gaia DR4 eclipsing-binary flags and SIMBAD dispositions are recorded per row (canary-gated TAP cones). Planted-box injections (300 quiet hosts x 18 depth/period/duration combinations) quantify recovery in tables.txt. The latent predecessor test for pixel-vetted objects is catalogue-level only and is printed in tables.txt; single-visit-per-filter caveat applies to every row.'
claim_type: discovery
status: candidate
kind: eclipsing-box-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1061-eclipsing-box-search/fig_folded.webp
    label: 'Folded light curves at P_best: PASS objects first by delta-chi2, then near-miss fill (mag minus filter median, points by filter)'
  - src: findings/assets/roman-1061-eclipsing-box-search/fig_blsspectra.webp
    label: 'BLS signal-residue spectra of top-3 objects versus period'
  - src: findings/assets/roman-1061-eclipsing-box-search/fig_injections.webp
    label: 'Planted-box injection recovery by depth, period and duration fraction (alias-family criterion)'
  - src: findings/assets/roman-1061-eclipsing-box-search/fig_planted.webp
    label: 'Planted-box example: quiet host light curve before and after planting a 0.60 mag box'
  - src: findings/assets/roman-1061-eclipsing-box-search/fig_counts.webp
    label: 'Counts at each frozen stage (log scale)'
  - src: findings/assets/roman-1061-eclipsing-box-search/fig_stamps.webp
    label: 'Pixel stamp montages for vetted objects: in-eclipse, out-of-eclipse, out-minus-in (per object row)'
  crosshair: false
  fov_arcsec: 3.4
  survey: auto
  blink_surveys: []
  scale_label: 'figures are plots and stamps, not survey cutouts'
  figure: findings/assets/roman-1061-eclipsing-box-search/fig_folded.webp
  figure_caption: '1061 eclipsing-box search - top folded light curves'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1061
summary_rows:
- label: Searched
  value: '5982 sources, 357379 good per-exposure points, span 0.282 d'
  dim: 'Seeds from compactgal master 1061_0 (ext_f158 false, fwhm<=0.6, stacked S/N>=15 in each of five filters, mag158 18-25); coverage n>=20, >=3 per filter'
- label: Frozen gates real versus control
  value: 'pre-screen 28 (+0 single-epoch); PASS after scramble+LOO 2; global scrambled control 11 of 2000'
  dim: 'exact D>=0.15 mag, dchi2>=40, D/sigma>=5, n_in>=3 in >=2 filters over >=2 cycles; p_emp<=0.01 (200 within-filter full-grid scrambles), LOO dchi2>=25'
- label: Dispositions
  value: 'Gaia DR4 vari cone (eclipsing flag listed) within 2 arcsec; SIMBAD Harvard TAP PASS-only 5 arcsec; Skydex 5 arcsec'
  dim: 'Canaries recorded in tables.txt; NOT_CHECKED quoted verbatim where a service failed'
- label: Planted boxes
  value: '300 quiet hosts x 18 combos (D 0.15/0.30/0.60 mag, P 0.03/0.08/0.20 d, q 0.05/0.12); recovery in tables.txt'
  dim: 'Alias-family recovery criterion; scramble gate not applied to injections'
- label: Pixel vetting
  value: 'capped at 6 objects; in/out stamps attached; verdicts in tables.txt'
  dim: 'L2 range-read aperture photometry at faintest in-eclipse vs brightest out point in one filter; latent check catalogue-level only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: Gaia DR4 (ESA TAP), SIMBAD (Harvard TAP), Skydex index.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing 2026-12-09)
reproduce:
  command: 'sh findings/code/roman-1061-eclipsing-box-search/run_all.sh'
  files:
  - findings/assets/roman-1061-eclipsing-box-search/fig_folded.webp
  - findings/assets/roman-1061-eclipsing-box-search/fig_blsspectra.webp
  - findings/assets/roman-1061-eclipsing-box-search/fig_injections.webp
  - findings/assets/roman-1061-eclipsing-box-search/fig_planted.webp
  - findings/assets/roman-1061-eclipsing-box-search/fig_counts.webp
  - findings/assets/roman-1061-eclipsing-box-search/fig_stamps.webp
  - findings/code/roman-1061-eclipsing-box-search/tables.txt
  - findings/code/roman-1061-eclipsing-box-search/run_all.sh
  - findings/code/roman-1061-eclipsing-box-search/RULES.md
  - findings/code/roman-1061-eclipsing-box-search/00_extract.py
  - findings/code/roman-1061-eclipsing-box-search/blslib.py
  - findings/code/roman-1061-eclipsing-box-search/01_bls.py
  - findings/code/roman-1061-eclipsing-box-search/02_scramble.py
  - findings/code/roman-1061-eclipsing-box-search/03_inject.py
  - findings/code/roman-1061-eclipsing-box-search/04_disposition.py
  - findings/code/roman-1061-eclipsing-box-search/05_pixel.py
  - findings/code/roman-1061-eclipsing-box-search/06_make_fig_entry.py
  - findings/code/roman-1061-eclipsing-box-search/calio.py
  - findings/roman-1061-eclipsing-box-search.md
  data_inputs: 'Public Roman bucket program 1061 L4 per-exposure catalogues (F062/F106/F146/F158/F213) and L2 cal range-reads for pixel vetting; compactgal master 1061_0 parquet (read-only reuse); Gaia DR4 vari cone (ESA TAP, 0.9 deg); SIMBAD Harvard TAP; Skydex index via code/skydex/match.py.'
---

## What was searched

Roman eclipsing-box (BLS) search in program 1061 (all five imaging filters, sequential blocks, span 0.282 d): 5982 sources searched, 28 pre-screen passers (0 further single-epoch near-misses), 2 pass scramble+leave-one-out, 2 headline UNKNOWN box-eclipse candidates passing every frozen gate including pixel vetting (periods are alias families). Rules were frozen 2026-12-13 before any BLS statistic (attached RULES.md). Program 1061's five imaging visits are sequential in time (F213, F062, F106, F158, F146; total span 0.282 d), so an eclipse must be seen in at least two filter blocks and at least two cycles to pass, and a unique period is in general not measurable: every period below is a best-fit alias-family value with the family listed per row. This search is disjoint in method from the sinusoidal Lomb-Scargle search in the same field (three filters, sine gates): here the template is a box, the gates are on exact box depth and in-eclipse counts in five filters, and any overlap with that search's three PASS positions is flagged per row in tables.txt. No eclipsing-binary claim is made beyond the frozen gates; headline rows are box-eclipse candidates with UNKNOWN disposition.

## Real against controls

Pre-screen (exact common depth>=0.15 mag, delta-chi2>=40, depth>=5 sigma, >=3 in-eclipse points in >=2 filters over >=2 cycles): 28 real, plus 0 single-epoch near-misses labelled separately and never promoted. Within-filter scrambles (200 per passer, mags permuted inside each filter block, full BLS grid re-run) plus leave-one-out: 2 PASS. Global control (one within-filter scramble of each of 2000 subsampled searched objects, full pipeline): 11 pass the pre-screen, so the pre-screen alone is not significant at this sample size; the PASS rows are those that additionally survive 200 full-grid scrambles and leave-one-out. Both headline depths (0.15-0.16 mag) sit just above the frozen 0.15 mag gate, and one headline row (ra 52.924, dec -52.786) coincides within 2 arcsec with a sinusoidal-search PASS position that that search itself flagged as partly detector-correlated; neither caveat is removed by the pixel passes, which are aperture-level only. No image-flag cut was applied. Odd/even-cycle and per-filter depths for passers are in tables.txt (diagnostics, not gates).

## UNKNOWN table (headline, 2)

| ra_deg | dec_deg | P_best_d | alias_family_periods_d | q | D_mag | dchi2 | n_in/cycles | SIMBAD | pixel | varnative |
|---|---|---|---|---|---|---|---|---|---|---|
| 52.66515 | -52.71689 | 0.04638 | 0.01398;0.01822;0.02616;0.03105;0.0349;0.03983;0.04638;0.05552;0.06913;0.0916;0.20409 | 0.06 | 0.161 | 124.4 | 5/5 | NO_HIT nan | PIXEL_PASS_CATALOGUE_LEVEL_LATENT_ONLY | nan |
| 52.92399 | -52.78624 | 0.05013 | 0.01288;0.01712;0.02552;0.0313;0.03578;0.04175;0.05013;0.06269;0.08368;0.12576 | 0.12 | 0.153 | 74.6 | 8/4 | NO_HIT nan | PIXEL_PASS_CATALOGUE_LEVEL_LATENT_ONLY | VARNATIVE_PASS_OVERLAP |

Pre-pixel UNKNOWN count is 2; pixel vetting was capped at 6 objects (truncation stated), so headline rows are exactly the pre-pixel UNKNOWNs that also pass pixel vetting. SIMBAD hits do not remove a row but are printed. Gaia DR4 vari matching used a fresh 0.9-degree vari_summary cone (canary-gated) with all in_vari_* flags listed and the eclipsing-binary flag highlighted; Skydex matching used match.py at 5 arcsec.

## Planted boxes and sensitivity

Planted boxes into 300 quiet searched hosts (depths 0.15/0.30/0.60 mag, periods 0.03/0.08/0.20 d, duration fractions 0.05/0.12): alias-family recovery by (D,P,q) is in tables.txt and the attached figure, with one planted example light curve attached. The scramble gate was not applied to injections. Sinusoidal sensitivity is not claimed.

## Checks, failures and not checked

Single visit per filter: the latent predecessor-pixel test is catalogue-level only (same-detector seed rows in the preceding one/two exposures of the same filter), printed per vetted object in tables.txt, and pixel passes carry that qualifier. Pixel vetting covers at most 6 objects. Gaia/SIMBAD failures, if any, are quoted as NOT_CHECKED with the canary outcome in tables.txt; an empty cone is never reported as absence without a passing canary.

## Figures

Folded light curves at P_best, BLS spectra, planted-box recovery, one planted example, stage counts, and in/out pixel stamp montages are attached and were viewed after generation.
