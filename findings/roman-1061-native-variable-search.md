---
id: roman-1061-native-variable-search
name: 'Roman program 1061: native multi-band variable search (F062/F158/F213)'
short_description: '1061 native multi-band LS variable search: 6354 searched, 3 PASS, 2 headline unknowns'
claim: 'In Roman program 1061 (Abell 3128 field; one visit per filter, F213 18 exposures then F062 36 then F158 18 on 2026-10-26/27, total span 0.243 d), a frozen weighted multi-band Lomb-Scargle search (per-filter means plus a common sinusoid in mag, frequency 3-80 per day) over 6354 point-like sources with per-exposure L4 detections in all three filters finds 5 pre-screen passers (power>=0.75, delta-chi2>=40, observed semi-amplitude>=0.10 mag). Within-filter scrambled controls (200 per passer) plus leave-one-out leave 3 PASS; the global scrambled control passes 0 of 2000. 3 PASS objects have no Gaia DR4 vari_summary match within 2 arcsec and no Skydex match within 5 arcsec (pre-pixel UNKNOWN); after capped pixel vetting (8 objects) the headline UNKNOWN-OBJECTS table lists 2 objects. Periods are best-alias-family values only - the 0.243 d baseline of three sequential filter blocks cannot uniquely resolve a period, and alias families are listed per row. SIMBAD dispositions are recorded per row (Harvard TAP, canary-gated). Injection recovery (sine only, 400 quiet hosts x 32 combos) is tabulated in tables.txt. No eclipsing/box sensitivity is claimed. The latent predecessor test for pixel-vetted objects is catalogue-level only and is printed in tables.txt; single-visit-per-filter caveat applies to every row.'
claim_type: discovery
status: candidate
kind: native-variable-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1061-native-variable-search/fig_lightcurves.webp
    label: 'Light curves: PASS objects first by delta-chi2, then near-miss fill (filter-median-subtracted mag_corr, model at f_best)'
  - src: findings/assets/roman-1061-native-variable-search/fig_powerspectra.webp
    label: 'Lomb-Scargle power spectra of top-3 objects versus period'
  - src: findings/assets/roman-1061-native-variable-search/fig_injections.webp
    label: 'Sine injection recovery by amplitude and period (alias-family criterion)'
  - src: findings/assets/roman-1061-native-variable-search/fig_counts.webp
    label: 'Counts at each frozen stage (log scale)'
  crosshair: false
  fov_arcsec: 3.4
  survey: auto
  blink_surveys: []
  scale_label: 'figures are plots, not sky cutouts'
  figure: findings/assets/roman-1061-native-variable-search/fig_lightcurves.webp
  figure_caption: '1061 native variable search - top light curves'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1061
summary_rows:
- label: Searched
  value: '6354 sources, 236848 good per-exposure points, span 0.243 d'
  dim: 'Seeds from compactgal master 1061_0 (ext_f158 false, fwhm<=0.6, stacked S/N>=15 each filter, mag158 18-25); coverage n>=12, F062>=4, F158>=3, F213>=3'
- label: Frozen gates real versus control
  value: 'pre-screen 5; PASS after scramble+LOO 3; global scrambled control 0 of 2000'
  dim: 'power>=0.75, dchi2>=40, A_obs>=0.10, p_emp<=0.01 (200 within-filter scrambles), LOO dchi2>=25'
- label: Dispositions
  value: 'Gaia DR4 vari cone matched within 2 arcsec; SIMBAD Harvard TAP PASS-only; Skydex 5 arcsec'
  dim: 'Canaries recorded in tables.txt; NOT_CHECKED quoted verbatim where a service failed'
- label: Injections
  value: '400 quiet hosts x 32 sine combos (A 0.05-0.40 mag, P 0.02-0.20 d); recovery in tables.txt'
  dim: 'Alias-family recovery criterion; no eclipsing sensitivity claimed'
- label: Pixel vetting
  value: 'capped at 8 objects; verdicts in tables.txt'
  dim: 'L2 range-read aperture photometry at brightest/faintest F062 points; latent check catalogue-level only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: Gaia DR4 (ESA TAP), SIMBAD (Harvard TAP), Skydex index.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing 2026-12-09)
reproduce:
  command: 'sh findings/code/roman-1061-native-variable-search/run_all.sh'
  files:
  - findings/assets/roman-1061-native-variable-search/fig_lightcurves.webp
  - findings/assets/roman-1061-native-variable-search/fig_powerspectra.webp
  - findings/assets/roman-1061-native-variable-search/fig_injections.webp
  - findings/assets/roman-1061-native-variable-search/fig_counts.webp
  - findings/code/roman-1061-native-variable-search/tables.txt
  - findings/code/roman-1061-native-variable-search/run_all.sh
  - findings/code/roman-1061-native-variable-search/RULES.md
  - findings/code/roman-1061-native-variable-search/00_extract.py
  - findings/code/roman-1061-native-variable-search/lslib.py
  - findings/code/roman-1061-native-variable-search/01_ls.py
  - findings/code/roman-1061-native-variable-search/02_scramble.py
  - findings/code/roman-1061-native-variable-search/03_inject.py
  - findings/code/roman-1061-native-variable-search/04_disposition.py
  - findings/code/roman-1061-native-variable-search/05_pixel.py
  - findings/code/roman-1061-native-variable-search/06_make_fig_entry.py
  - findings/code/roman-1061-native-variable-search/calio.py
  - findings/roman-1061-native-variable-search.md
  data_inputs: 'Public Roman bucket program 1061 L4 per-exposure catalogues (F062/F158/F213) and L2 cal range-reads for pixel vetting; compactgal master 1061_0 parquet (read-only reuse); Gaia DR4 vari cone (ESA TAP, 0.9 deg); SIMBAD Harvard TAP; Skydex index via code/skydex/match.py.'
---

## What was searched

Roman-native multi-band Lomb-Scargle search in program 1061 (F062+F158+F213 per-exposure L4 light curves): 6354 sources searched, 5 pre-screen passers, 3 pass scramble+leave-one-out, 2 headline UNKNOWN objects passing every frozen gate including pixel vetting (periods are alias families, baseline 0.243 d). Rules were frozen 2026-12-13 before any Lomb-Scargle statistic (attached RULES.md). Program 1061 has exactly one visit per filter and the three filters are sequential in time (F213, then F062, then F158; total span 0.243 d), so only sub-day sinusoidal variability is accessible and a unique period is in general not measurable: every period below is a best-fit alias-family value, with the family listed per row. This is disjoint from the static F213 colour census in the same field (no time series) and from the Kepler-tile native search (different field, two-epoch cadence).

## Real against controls

Pre-screen (power>=0.75, delta-chi2>=40, observed-model semi-amplitude>=0.10 mag): 5 real. Within-filter scrambles (200 per passer, mags permuted inside each filter block so colours are preserved) plus leave-one-out: 3 PASS. Global control (one within-filter scramble of each of 2000 subsampled searched objects, full pre-screen): 0 pass. Analytic FAP (Meff=100) is reported beside empirical FAP in tables.txt, never alone. No image-flag cut was applied.

## UNKNOWN-OBJECTS table (headline, 2)

| ra_deg | dec_deg | P_best_d | alias_family_periods_d | A_obs_mag | dchi2 | power | SIMBAD | pixel |
|---|---|---|---|---|---|---|---|---|
| 52.60853 | -53.00795 | 0.04847 | 0.0196;0.02446;0.0297;0.03251;0.0341;0.04004;0.04847;0.06141;0.08376;0.09524;0.1317 | 0.179 | 162.9 | 0.866 | NO_HIT nan | PIXEL_PASS_CATALOGUE_LEVEL_LATENT_ONLY |
| 52.92399 | -52.78624 | 0.05266 | 0.02031;0.02554;0.03012;0.0344;0.03514;0.04215;0.05266;0.07015;0.10505;0.11228;0.20903 | 0.170 | 72.8 | 0.832 | NO_HIT nan | PIXEL_PASS_CATALOGUE_LEVEL_LATENT_ONLY |

Pre-pixel UNKNOWN count is 3; pixel vetting was capped at 8 objects (truncation stated), so headline rows are exactly the pre-pixel UNKNOWNs that also pass pixel vetting. SIMBAD hits do not remove a row but are printed. Gaia DR4 vari matching used a fresh 0.9-degree vari_summary cone (canary-gated); Skydex matching used match.py at 5 arcsec. Post-hoc detector diagnostic (reported, not gated, in tables.txt): per-detector median residuals for the PASS objects are in places detector-correlated (for example idx 2966 is faint on detector 10 in all three filters), while the ensemble per-exposure detector medians are <0.04 mag, so a global detector zeropoint error does not explain them; a position-dependent or blend explanation on the minority detector cannot be excluded from catalogue data alone, and the pixel passes are aperture-level only. The third PASS object (idx 10862) fails pixel vetting on a neighbour within 9 px at the faint point and is not in the headline table.

## Injections and sensitivity

Sine injections into 400 quiet searched hosts (semi-amplitudes 0.05/0.10/0.20/0.40 mag, periods 0.02/0.05/0.10/0.20 d, two phases): alias-family recovery by (A,P) is in tables.txt and the attached figure. The scramble gate was not applied to injections. Eclipsing/box-shaped sensitivity was not measured.

## Checks, failures and not checked

Single visit per filter: the latent predecessor-pixel test is catalogue-level only (same-detector seed rows in the preceding one/two F062 exposures), printed per vetted object in tables.txt, and pixel passes carry that qualifier. Pixel vetting covers at most 8 objects. Gaia/SIMBAD failures, if any, are quoted as NOT_CHECKED with the canary outcome in tables.txt; an empty cone is never reported as absence without a passing canary. Detector-level splits are available through the per-point detector column in the rebuilt light curves.

## Figures

Top light curves with best-fit models, power spectra, injection recovery, and stage counts are attached and were viewed after generation.
