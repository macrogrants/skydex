---
id: roman-1043-pooled-period-search
name: Roman program 1043 pooled F062+F158 period search
batch_count: 16
short_description: '541 Roman periods pass pooled LS gates in program 1043; 3 unknown(s) after pixel, Gaia DR4 and SIMBAD vetting'
claim: 'A Lomb-Scargle search of pooled-normalised F062+F158 light curves in Roman program 1043 (191 exposure-filters, 17 dates, 2026-09-20 to 2026-12-06) finds 3,435 sources at the frozen L1 power gate against 3/6/5 in three within-filter scrambles, and 541 pass the full L1-L4 gates. Of the 16 highest-power passers taken to pixel vetting, 3 capped finalist(s) pass every frozen gate and have no Gaia DR4 variable and no SIMBAD variable counterpart: sid 41117 at 293.97322, +46.49545 with period 3.7192 d; sid 549071 at 294.86668, +46.42858 with period 0.13157 d; sid 50594 at 293.89378, +46.56584 with period 0.19232 d. Periods shorter than about 2 d are alias families on this cadence (see Inferred and the injection table); the 3-epoch x 4-repeat cadence alone recovers the correct period class in at most 2.6% of injections at any lowered power threshold, and none at the frozen gate.'
claim_type: new discovery
status: candidate
kind: periodic-variable-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/roman-1043-pooled-period-search/fig2_power_window.png
  figure_caption: 'Top: best-period Lomb-Scargle power for the 55,976 searched sources (red line: frozen L1 gate at power 18). Bottom: spectral window of the 191 exposure-filter cadence; the 1-day sampling comb and the tight intra-night clusters alias short periods.'
  fov_arcsec: 36
coords:
  ra_deg: 294.37
  dec_deg: 46.32
  epoch_mjd: 61344.0
identifiers:
- Roman program 1043 pointing (RA 294.37, Dec 46.32), F062+F158
summary_rows:
- label: searched
  value: '60,266 parent sources'
  dim: '55,976 LS-searched (variability pre-filter); 191 F062/F158 exposure-filters on 17 dates'
- label: L1 passers, real vs scramble
  value: '3,435 vs 3/6/5'
  dim: 'three within-filter time scrambles; time reversal gives 3,435 (a sinusoid reversed is a sinusoid: sanity control only)'
- label: L1-L4 passers
  value: '541'
  dim: 'power, amplitude, drop-one-point and both-filters gates; 16 taken to pixel vetting (cap, ranked by power)'
- label: unknown objects
  value: '3'
  dim: 'pixel PASS + no Gaia DR4 variable + no SIMBAD variable + no Skydex match (see verdict table)'
- label: injection recovery (full cadence)
  value: '0.31 period-class, 0.60 any-period'
  dim: '900 injections, 6 periods x 3 amplitudes; table in Evidence'
- label: 3 epochs x 4 repeats cadence
  value: '0.00 at frozen gate'
  dim: '12 pooled points cannot reach normalised power 18 (observed max 6.4 in 900 injections); period-class fraction at lower powers <=0.026'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope, WFI, program 1043 (CAR-201 Ice Characterization, PI Perkins), public commissioning release via the STScI public bucket'
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: 'Roman WFI commissioning public release (STScI bucket stpubdata/roman/public/1043)'
  release: 'L4 per-exposure catalogues and L2 cal images, program 1043, 2026-09-20 to 2026-12-06'
  usage_rules: 'Public products; no proprietary restriction stated in the bucket listing'
known_check:
  date: '2026-12-13'
  sources: ['SIMBAD TAP cone 30 arcsec (Harvard mirror, canary on M31 passed)', 'Gaia DR4 TAP (gea.esac.esa.int; canaries on gaiadr4.vari_rrlyrae, gaia_source and vari_summary passed)', 'Skydex position index (commit a43b032, 2026-12-12) cone 10 arcsec']
  result: 'see the per-finalist verdict table; query extracts staged as tables'
reported_to: 'not yet'
reproduce:
  command: 'bash findings/code/roman-1043-pooled-period-search/run_all.sh'
  files:
  - path: findings/code/roman-1043-pooled-period-search/00_download.py
    label: 'Download F062/F158 L4 catalogues to a compact cache (1 worker, load-gated)'
  - path: findings/code/roman-1043-pooled-period-search/01_build.py
    label: 'Frozen cuts, 1-arcsec clustering, parent sample and matrices'
  - path: findings/code/roman-1043-pooled-period-search/02_lc_ls.py
    label: 'Pooled-normalised light curves, batch Lomb-Scargle, scramble and reversal controls'
  - path: findings/code/roman-1043-pooled-period-search/03_finalists.py
    label: 'L2-L4 refits, Baluev FAP, drop-one test, ranking to the pixel cap'
  - path: findings/code/roman-1043-pooled-period-search/04_injections.py
    label: '900 injected sinusoids, full cadence and 3x4 cadence efficiency'
  - path: findings/code/roman-1043-pooled-period-search/04b_c3finalists.py
    label: '3x4-cadence diagnostic for capped finalists'
  - path: findings/code/roman-1043-pooled-period-search/05_pixel.py
    label: 'Pixel stamps from L2 cal images for capped finalists'
  - path: findings/code/roman-1043-pooled-period-search/05c_latent2.py
    label: 'Latent-image catalogue check (previous-visit predecessor test)'
  - path: findings/code/roman-1043-pooled-period-search/06_known.py
    label: 'SIMBAD cones and Skydex index matching'
  - path: findings/code/roman-1043-pooled-period-search/06b_gaia.py
    label: 'Gaia DR4 cone, proper-motion propagation and vari-table presence queries'
  - path: findings/code/roman-1043-pooled-period-search/07_figs.py
    label: 'Figures: funnel, power/window, folded light curves, pixel contact sheet'
  - path: findings/code/roman-1043-pooled-period-search/08_verdicts_entry.py
    label: 'Verdicts and this entry'
  - path: findings/code/roman-1043-pooled-period-search/RULES.md
    label: 'Frozen rules, gates and dated amendments'
  - path: findings/code/roman-1043-pooled-period-search/pixel_verdicts.csv
    label: 'Pixel inspection verdicts per capped finalist'
  - path: findings/code/roman-1043-pooled-period-search/verdicts.csv
    label: 'Per-finalist verdict table (staged copy)'
  - path: findings/code/roman-1043-pooled-period-search/unknown_objects.csv
    label: 'Headline UNKNOWN-OBJECTS table (staged copy)'
  - path: findings/code/roman-1043-pooled-period-search/counts_tables.txt
    label: 'Gate, control and injection count tables (staged copy)'
  data_inputs: 'Public STScI bucket roman/public/1043 L4 catalogues (F062/F158) and L2 cal images; Gaia DR4 TAP; SIMBAD TAP; the local Skydex position index. Raw catalogues are rebuilt by 00_download.py and are not staged.'
---

## Evidence
- **Dataset.** Program 1043 is one repeatedly visited pointing (RA ~294.37, Dec ~46.32) in the Kepler field. F062 and F158 per-exposure L4 catalogues: 191 exposure-filters (103 F062, 88 F158) on 17 dates from 2026-09-20 to 2026-12-06 (77.1 d baseline), 3,438 detector catalogues, 22,059,099 rows. Frozen per-detection cuts (S/N>=5, sharpness 0.3-1.3, not extended, PSF/image bad-flag bits) keep 11,655,679 detections; 1-arcsec clustering gives 1,124,177 clusters (most singletons are faint one-exposure catalogue rows). The parent sample (both filters >=8 detections, >=8 dates) has 60,266 sources. First-in-visit exposures are largely trailed: the frozen point-source cuts remove ~85% of their rows, so those columns contribute few points (stated data limitation, not a gate change).
- **Pooled light curves.** Each filter is normalised by its own per-source median, a per-exposure common mode is subtracted, and the two filters are pooled. The LS-searched set (55,976 sources) is the variability pre-filter (chi2_red>=3 or p90-p10>=0.10); that pre-filter is loose (93% of the parent) because catalogue errors are underestimated for bright sources — the period gates below are the claim.
- **Controls.** Real L1 (normalised power>=18) passers: 3,435. Three scrambles (values shuffled within source and filter, times/errors fixed): 3, 6, 5. Time reversal: 3,435 — identical by construction for a sinusoid, reported as a sanity check only. The huge real-vs-scramble excess is the expected periodic-variable population of the Kepler field (RR Lyrae, eclipsing and rotating stars), not a new population: 10 of the 16 pixel-vetted finalists are catalogued SIMBAD variables within 0.3 arcsec (EB*/RR*), which is the positive-control recovery.
- **Injection efficiency (full cadence, 900 injections into 300 quiet hosts).** Period-class recovery = correct period, a 1/day alias, or a harmonic, at the frozen L1+L2 gates:

| P_inj (d) | semi-amp | n | period-class | any-period |
|---|---|---|---|---|
| 0.11 | 0.02 | 50 | 0.02 | 0.02 |
| 0.11 | 0.05 | 50 | 0.64 | 0.78 |
| 0.11 | 0.15 | 50 | 0.90 | 0.94 |
| 0.31 | 0.02 | 50 | 0.02 | 0.04 |
| 0.31 | 0.05 | 50 | 0.80 | 0.82 |
| 0.31 | 0.15 | 50 | 0.68 | 0.96 |
| 0.97 | 0.02 | 50 | 0.00 | 0.04 |
| 0.97 | 0.05 | 50 | 0.38 | 0.84 |
| 0.97 | 0.15 | 50 | 0.68 | 1.00 |
| 3.1 | 0.02 | 50 | 0.00 | 0.04 |
| 3.1 | 0.05 | 50 | 0.18 | 0.64 |
| 3.1 | 0.15 | 50 | 0.34 | 1.00 |
| 9.7 | 0.02 | 50 | 0.00 | 0.00 |
| 9.7 | 0.05 | 50 | 0.48 | 0.66 |
| 9.7 | 0.15 | 50 | 0.54 | 0.98 |
| 27 | 0.02 | 50 | 0.00 | 0.02 |
| 27 | 0.05 | 50 | 0.00 | 0.94 |
| 27 | 0.15 | 50 | 0.00 | 1.00 |

  Long periods (27 d) are detected as variable (94-100% any-period) but never recovered at the injected period — the cadence aliases them. The 0.97 d row is the expected 1-day alias trap.
- **The 3-epoch x 4-repeat cadence (kepcolvar-matched diagnostic).** First 2 F062 + first 2 F158 points on each of the first 3 dates (2026-09-20/21/28; 12 pooled points): 0/900 injections pass the frozen gate (the normalised power of 12 points cannot reach 18; observed maximum 6.4), and even at a lowered power>=4 the correct period class is recovered in only 2.6% of passing injections. Five of the 16 finalists have no valid points at all on that cadence (their field coverage starts later). A period search on 3x4 alone is therefore not informative for this field; the headline result uses the full 17-date cadence.
- **Pixel vetting.** All 32 stamps (best + different-date detection per finalist) were inspected: 15 PASS, 1 UNCLEAR (rank 9, sid 205734: a close companion ~0.5 arcsec NE blends the centre on both dates, so the variable component cannot be assigned). The latent-image catalogue test (previous-visit window, same detector/pixel, other sources with AB<17.5, F062/F158 cache only) finds no bright predecessor for any finalist; all finalists are detected on 10-17 dates over 77 d, which a 1-2-exposure latent cannot mimic. Other-filter predecessor exposures are outside the downloaded cache and were not searched (stated limitation).

## Measured
UNKNOWN-OBJECTS headline table (3 row(s); periods are the top LS peak, with the alias family where the second peak is within 10% in power):

- sid 41117 (rank 3): RA 293.973224, Dec 46.495451; F062 AB 20.65, F158 AB 18.48; P = 3.7192 d (alias family); LS power 56.9, Baluev FAP 4.9e-19; semi-amplitude 0.037 +- 0.001; 93 F062 + 81 F158 detections on 17 dates.
- sid 549071 (rank 8): RA 294.866679, Dec 46.428577; F062 AB 22.41, F158 AB 20.46; P = 0.13157 d (alias family); LS power 45.6, Baluev FAP 5.5e-36; semi-amplitude 0.095 +- 0.002; 65 F062 + 52 F158 detections on 10 dates.
- sid 50594 (rank 11): RA 293.893780, Dec 46.565844; F062 AB 22.75, F158 AB 20.51; P = 0.19232 d (alias family); LS power 42.5, Baluev FAP 5.8e-35; semi-amplitude 0.478 +- 0.001; 87 F062 + 73 F158 detections on 17 dates.

Finalist verdicts (all 16 pixel-vetted passers):

| sid | rank | RA | Dec | P_top (d) | LS power | semi-amp | pixel | verdict |
|---|---|---|---|---|---|---|---|---|
| 49791 | 1 | 293.893814 | 46.600585 | 0.16543 | 85.4 | 0.226 | PASS | KNOWN-VARIABLE-SIMBAD |
| 545166 | 2 | 294.730547 | 46.555660 | 0.14121 | 61.4 | 0.231 | PASS | KNOWN-VARIABLE-SIMBAD |
| 41117 | 3 | 293.973224 | 46.495451 | 3.7192 | 56.9 | 0.037 | PASS | UNKNOWN |
| 548267 | 4 | 294.794794 | 46.506536 | 0.12928 | 53.2 | 0.298 | PASS | KNOWN-VARIABLE-SIMBAD |
| 49763 | 5 | 293.867758 | 46.606628 | 0.18967 | 50.2 | 0.110 | PASS | KNOWN-VARIABLE-SIMBAD |
| 65295 | 6 | 293.761896 | 46.443700 | 0.47 | 50.1 | 0.117 | PASS | KNOWN-VARIABLE-SIMBAD |
| 28612 | 7 | 294.761051 | 46.184889 | 0.14209 | 47.1 | 0.223 | PASS | KNOWN-VARIABLE-SIMBAD |
| 549071 | 8 | 294.866679 | 46.428577 | 0.13157 | 45.6 | 0.095 | PASS | UNKNOWN |
| 205734 | 9 | 294.822407 | 46.385578 | 0.86934 | 44.9 | 0.357 | UNCLEAR | PIXEL-UNCLEAR |
| 556636 | 10 | 293.757757 | 46.355257 | 0.13641 | 43.5 | 0.095 | PASS | KNOWN-VARIABLE-SIMBAD |
| 50594 | 11 | 293.893780 | 46.565844 | 0.19232 | 42.5 | 0.478 | PASS | UNKNOWN |
| 61478 | 12 | 294.335254 | 46.582198 | 0.27228 | 42.4 | 0.185 | PASS | KNOWN-VARIABLE-SIMBAD |
| 33743 | 13 | 294.193237 | 46.396764 | 0.16586 | 40.2 | 0.092 | PASS | KNOWN-VARIABLE-SIMBAD |
| 22085 | 14 | 294.635733 | 46.379816 | 0.19232 | 39.6 | 0.326 | PASS | LS-ALIAS-ONLY |
| 201841 | 15 | 294.579804 | 46.463012 | 0.55765 | 39.5 | 0.194 | PASS | KNOWN-VARIABLE-SIMBAD |
| 549001 | 16 | 294.784541 | 46.521159 | 0.46547 | 38.5 | 0.039 | PASS | LS-ALIAS-ONLY |

Beyond the cap, 525 further L1-L4 passers are catalogue-level only (verdict NOT-PIXEL-VETTED-CAP; counts in the staged tables). Catalogue magnitudes, counts and FAPs per finalist are in the staged verdicts table.

## Inferred
- The 3 UNKNOWN row(s) above are uncatalogued periodic point sources *as far as the catalogues actually queried* (Gaia DR4 vari tables, SIMBAD cones, Skydex index). No physical class is asserted; a Gaia DR4 non-hit is "no DR4 variable classification", not "not variable" — DR4 variability completeness falls for faint/red sources. The Gaia presence queries covered the specific vari_* tables listed in 06b_gaia.py (vari_rrlyrae, vari_cepheid, vari_eclipsing_binary, vari_long_period_variable, vari_short_timescale, vari_unsupervised, vari_flaring_star, vari_rotation_modulation, vari_agn, vari_yso, vari_planetary_transit, vari_microlensing, vari_pms_oscillator, vari_compact_companion); gaiadr4.vari_summary presence queries timed out repeatedly at the Gaia TAP service and were dropped after the canary (dated amendment in RULES.md), so a source present only in vari_summary would be missed by the Gaia check — of the 16 finalists, 10 are in any case catalogued SIMBAD variables, and the three UNKNOWN rows have no SIMBAD variable within 30 arcsec.
- **Aliasing limits (part of the result).** Intra-night points span ~0.4 h (some nights two cycles 1.4-18 h apart); nights are separated by 1-25 d. For periods below ~2 d the top LS peak is one member of an alias family (1/day comb from nightly sampling plus the exact repeat spacings); where the second peak is within 10% in power the entry reports the family, not a unique period. The injection table quantifies this: short periods at >=5% semi-amplitude are recovered (exact/alias/harmonic) 64-96% of the time, 27 d periods 0% at the injected period. On the 3x4 cadence alone, essentially nothing is recoverable.
- Dedup vs the colour-change search on the same pointings (kepcolvar, PR1360 in the coordinator brief): that observable is colour change between epochs; this entry measures pooled periods/amplitudes and makes no colour claim. kepcolvar's folders and object list were not present on the host where this analysis ran, so row-level dedup against it was not possible; dedup here is by observable plus the Skydex position index (0/16 matches within 10 arcsec at index commit a43b032, 2026-12-12). Any overlap in objects would be a repeat detection of a known variable, per-finalist dispositions above, not a second claim.

## Confidence
High for the existence of the periodic population and for the stated efficiencies/controls (real 3,435 vs scrambles <=6 at L1; pixel PASS on two dates for 15/16 finalists). Moderate for any individual UNKNOWN period: it is a top-peak period with a stated alias family, on a cadence whose injection recovery at that period/amplitude is tabulated above. The Baluev FAPs assume white noise with catalogue errors and are reported as diagnostics; the claim gates are the frozen power/amplitude/drop-one/both-filter gates plus the scramble population control.

## Left out
- First-in-visit (trailed) exposures contribute few usable points under the frozen cuts (above).
- 525 L1-L4 passers beyond the power-ranked cap of 16 were not pixel-vetted and are not claimed.
- Sky-cell coadd catalogues, filters other than F062/F158, and other-filter predecessor exposures for the latent test were not used.
- No spectroscopy, no colour-change analysis (separate observable, see Inferred), no TNS/AAVSO/GCN/MPC checks (not authorised).

## Open questions
- Per-finalist alias resolution needs a cadence with intra-night coverage at other hour angles (e.g. the other Roman filters on the same nights, used as independent light curves, or Gaia epoch photometry for the DR4-matched sources).
- Whether any UNKNOWN row is a known Kepler/K2 variable missed by the SIMBAD/Gaia cones queried here can be settled by a KOI/KepVar catalogue cross-match, not done in this entry.

## Reproduce
From the project root: `bash code/muse_1043deepvar/run_all.sh` rebuilds the compact catalogue cache from the public bucket (raw files are deleted after each step), the parent sample, light curves, LS tables, controls, injections, stamps, known-object checks, figures and this entry. Staged copies of the rules, scripts, verdict tables and figures are attached under `findings/code/roman-1043-pooled-period-search/` and `findings/assets/roman-1043-pooled-period-search/`.

## Corrections
- 2026-12-13: ls_top catalogue columns were mis-joined in the first LS run (periods, powers, row and sid were correct); 03_finalists.py rejoins catalogue data by sid and the join in 02_lc_ls.py is fixed. No gate changed.
- 2026-12-13: the 3x4 diagnostic cadence was corrected from first-4-chronological (single-filter) to 2xF062+2xF158 per date before any C3 result was used; a previous-visit latent test (05c) supersedes the within-visit test (05b), which flagged the sources themselves.
