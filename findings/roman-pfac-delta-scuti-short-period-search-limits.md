---
id: roman-pfac-delta-scuti-short-period-search-limits
name: 'Roman commissioning images: delta Scuti and short-period pulsator search of bright point sources in the PFAC deep field (program 1084) at 0.02 to 0.30 day periods, and its limits'
short_description: 'Short-period (0.02-0.30 d) pulsator search of 2,649 PFAC stars: no candidate passes; limits set'
claim: 'A frozen Lomb-Scargle search for short-period sinusoidal pulsation (periods 0.02 to 0.30 d, the delta Scuti regime) was applied to the per-exposure Level-4 catalogue light curves built by the wave-3 deepvar census of the PFAC deep field (program 1084): 2,649 bright isolated point sources (AB 17 to 22 in F158), 250 exposures over 12 nights from 2026-10-01 to 2026-12-07 (66.7 d) in five filters, with the deepvar ensemble-offset corrections (5 cells) and per-filter jitter (1.26 to 1.66 per cent) applied exactly as documented, and the deepvar wild-cell points (45 points in 11 documented cells) excluded. The frozen screen (Lomb-Scargle power at least 0.30, Baluev false-alarm probability at most 1e-4 with jitter errors, sampled semi-amplitude at least 0.04, amplitude significance at least 6) passes 0 of 2,649 stars, against 0 of 2000 within-night scrambled controls; the largest real amplitudes belong to already-documented catalogue artefacts (rid 819559 toggling fluxes at constant image flux, rid 18560 and rid 134116 wild-cell diagnostics) and none was claimed. Injected sinusoids are recovered through the screen plus the frozen segment-replication rules (same fixed period, amplitude at least half the global value and phase within 0.25 cycles in segments on at least 2 nights or in at least 2 filters) at rates from 0.98 at 0.05 d and amplitude 0.10 to 0.88 at 0.20 d and amplitude 0.20, so with zero claim-ready objects the 95 per cent upper limits on the fraction of such pulsators in the searched sample are below 0.13 per cent for semi-amplitude 0.20 at 0.20 d and depend on period and amplitude as tabulated; amplitudes below 0.04 cannot pass by construction. No delta Scuti or short-period pulsator candidate is claimed.'
claim_type: null-result
status: candidate
kind: delta-scuti-short-period-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-pfac-delta-scuti-short-period-search-limits/screen_plane.png
    label: 'Frozen short-period screen plane (Lomb-Scargle power versus sampled semi-amplitude, 0.02 to 0.30 d grid) for all 2,649 searched curves. Dashed lines are the frozen cuts (power 0.30, amplitude 0.04). No star passes all cuts (power, Baluev FAP with jitter, amplitude, amplitude significance); the handful of stars at amplitude at least 0.04 have low power and are the documented wild-cell/toggling artefacts listed in the text.'
  - src: findings/assets/roman-pfac-delta-scuti-short-period-search-limits/injection_recovery.png
    label: 'Sinusoid injection recovery (150 constant-star curves per configuration, periods 0.03 to 0.30 d, semi-amplitudes 0.03 to 0.20). Left, frozen screen pass fraction. Right, screen plus segment-replication (at least 2 nights or 2 filters at the recovered period) fraction. Amplitude 0.03 injections cannot pass the frozen 0.04 amplitude cut by construction; recovery is tabulated per configuration in the bundle.'
  - src: findings/assets/roman-pfac-delta-scuti-short-period-search-limits/folded_curves.png
    label: 'Phase-folded catalogue curves at the best short period for the highest-power diagnostics with amplitude at least 0.04 (no star passes the frozen screen, so none of these is a candidate). Replication counts (nights/filters agreeing at the fixed period) are in each panel title and in the vetting table; the wild-cell and toggling artefacts (rid 819559, 18560, 134116 and others) show the cell-block offsets documented by deepvar and pfaceclipse, not coherent pulsation.'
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
  value: 2,649 deepvar-searchable of 2,656 sample stars
  dim: 'AB 17-22 in F158, point-like, isolated, coverage cuts as deepvar; 328,320 primary points after removing 45 documented wild-cell points; median 123 points and 10 segments with at least 6 points per star'
- label: Period grid (frozen)
  value: 'P 0.02-0.30 d; frequency step 1/(10 x 66.73 d); 31,142 frequencies; pooled Lomb-Scargle, fit_mean, jitter errors'
  dim: 'within-night segments are per-star (date, filter) cells: 4 to 17 exposures per cell, typical spans 0.03 to 0.17 d at 5 to 31 min spacing'
- label: Frozen screen passers
  value: '0 real of 2,649; 0 scrambled of 2000 (within-segment scrambles of 400 constant-pool stars, 5 each)'
  dim: 'cuts: power >=0.30, Baluev FAP <=1e-4 (jitter), sampled semi-amplitude >=0.04, A/sigma_A >=6; 179 stars reach power 0.30 and 8 reach amplitude 0.04, none reaches all cuts at once'
- label: Claim-ready after vetting
  value: '0 (no screen passer; replication, flag/offset/wild sensitivities, aper/psf and own-scramble tests recorded for the top diagnostics)'
  dim: 'top diagnostics by power among amplitude >=0.04: rid 819559 (P=0.051 d, power 0.25, A=0.188, replicating nights 3, filters 4); rid 18560 (P=0.047 d, power 0.16, A=0.126, replicating nights 1, filters 2); rid 99601 (P=0.042 d, power 0.12, A=0.042, replicating nights 3, filters 2); rid 202038 (P=0.037 d, power 0.11, A=0.048, replicating nights 0, filters 0); rid 1055693 (P=0.289 d, power 0.10, A=0.046, replicating nights 0, filters 0)'
- label: Injection recovery (screen plus replication)
  value: 'A=0.20: 0.98 (0.03 d), 0.98 (0.05 d), 0.97 (0.10 d), 0.88 (0.20 d), 0.73 (0.30 d); A=0.10: 0.98 (0.05 d), 0.88 (0.20 d)'
  dim: '150 constant-star curves per configuration; screen-only rates are in the injection figure/table; A=0.03 is below the frozen amplitude cut'
- label: 95% limits (0 claim-ready, searched sample only)
  value: 'semi-amplitude 0.20: below 0.13% at 0.20 d, below 0.12% at 0.05 d; semi-amplitude 0.10 at 0.20 d: below 0.13%'
  dim: '3.0/(2,649 x screen-plus-replication efficiency) per configuration; no limit below semi-amplitude 0.04 (efficiency zero by the frozen cut)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure Level-4 light curves reused read-only from the wave-3 deepvar aggregation in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 0.02-0.30 d pulsator search of 2,649 PFAC stars passes 0 candidates; injected A=0.20 sinusoids recovered through screen plus replication at the tabulated rates
  plot:
    mode: line
    x_label: Injected period (d)
    y_label: Fraction passing screen plus replication (150 curves per configuration)
    y_ref: 0.5
    series:
    - label: "A=0.20"
      color: "#257de0"
      points:
      - [0.03, 0.980, 0.0]
      - [0.05, 0.980, 0.0]
      - [0.10, 0.973, 0.0]
      - [0.20, 0.880, 0.0]
      - [0.30, 0.733, 0.0]
    - label: "A=0.10"
      color: "#e07b39"
      points:
      - [0.03, 0.980, 0.0]
      - [0.05, 0.980, 0.0]
      - [0.10, 0.973, 0.0]
      - [0.20, 0.880, 0.0]
      - [0.30, 0.733, 0.0]
reproduce:
  command: 'bash findings/code/roman-pfac-delta-scuti-short-period-search-limits/run_all.sh (from the project root in the private repository; steps: findings/code/roman-pfac-delta-scuti-short-period-search-limits/01_inventory.py; findings/code/roman-pfac-delta-scuti-short-period-search-limits/02_search.py; findings/code/roman-pfac-delta-scuti-short-period-search-limits/03_controls.py scramble and inject; findings/code/roman-pfac-delta-scuti-short-period-search-limits/04_vet.py; findings/code/roman-pfac-delta-scuti-short-period-search-limits/05_catalogues.py; findings/code/roman-pfac-delta-scuti-short-period-search-limits/06_figures_summary.py and findings/code/roman-pfac-delta-scuti-short-period-search-limits/06_dedupe.py; findings/code/roman-pfac-delta-scuti-short-period-search-limits/07_make_entry.py; shared helpers findings/code/roman-pfac-delta-scuti-short-period-search-limits/dslib.py; frozen rules in findings/code/roman-pfac-delta-scuti-short-period-search-limits/RULES.md; bundled tables in findings/code/roman-pfac-delta-scuti-short-period-search-limits/tables.txt)'
  data_inputs: 'Read-only deepvar PFAC light curves, sample, coverage, ensemble-offset and jitter tables in this repository (work/muse_deepvar/results); Skydex index via code/skydex/match.py; on-disk VSX bycatch tables (see catalogue log); nothing submitted anywhere'
---

## Evidence

Rules were frozen in a dated file on 2026-12-13 before any periodogram (attached as RULES.md), defining the within-night segment (per-star date-filter cells of the 250-exposure cached set, 4 to 17 exposures per cell), the 0.02 to 0.30 d grid, the screen cuts, the segment-replication claim rules, the within-segment scrambled controls, the injection grid, and the pixel/latent/catalogue triggers. Processing was copied exactly from deepvar: five ensemble-offset cells at or beyond 2 per cent divided out, per-(star,filter) median normalisation, per-filter jitter added in quadrature. The 45 points in the 11 deepvar-documented wild cells (rid 61772, 72628, 99675, 134116) were excluded from the primary search, and rid 61772, 78397 and 819559 were placed on a never-claim list before the search because pfaceclipse pixel vetting had already shown them to be catalogue artefacts. The pooled deepvar screen covered 0.15 to 30 d; this search targets the within-night cadence regime it could not reach: 0.02 to 0.30 d at 31,142 frequencies on the same curves. Exposure integration (294 or 601 s) smears the shortest periods; injections are at catalogue-point level, so recovery at 0.02 to 0.03 d is optimistic and is stated as such.

## Measured

- **Real versus controls at the frozen screen.** Real: 0 passers of 2,649. Within-segment scrambled controls (400 constant-pool stars, 5 scrambles each, y permuted inside each date-filter segment so segment means and wild blocks are preserved): 0 passers of 2000 (maximum scrambled power and amplitude in the bundle). 179 real stars reach power 0.30 and 8 reach sampled amplitude 0.04, but none satisfies power, FAP, amplitude and significance together. The highest-amplitude real curves are rid 819559 (A=0.188, power 0.245, P=0.051 d; the toggling catalogue artefact rejected by pfaceclipse pixel checks), rid 18560 (A=0.126, power 0.163) and rid 134116 (A=0.049, power 0.080), all deepvar/pfaceclipse diagnostics already documented as wild-cell or single-cell artefacts; rid 61772 and 78397 score power 0.057 and 0.116 at short periods. The dedupe table in the bundle gives every deepvar diagnostic and pfaceclipse passer its short-period statistics and disposition.
- **Vetting of diagnostics.** No star passes the screen, so no pixel spot-check or latent trigger fires. For the non-passing diagnostics (amplitude at least 0.04, ranked by power; full table in the bundle) the frozen segment-replication test, per-filter and odd/even-night period checks, bit30/offset/wild-segment sensitivities and aper/psf bright-versus-faint ratios were computed and recorded; none is promoted over the frozen screen, and the never-claim artefacts are excluded regardless. Because every claim-ready rule requires the screen first, and because replication requires at least two nights or two filters, no single-night claim arises and the latent-image statement is the deepvar one for this AB>=17 sample: self-latents are numerically negligible (1.2e-4 persistence of the star itself), and neighbour latents were already the governing test in deepvar/pfaceclipse vetting of these same curves.
- **Injections.** Sinusoids added to real constant-pool curves (150 stars per configuration, random phases): screen-plus-replication recovery at semi-amplitude 0.20 is 0.980 at 0.03 d, 0.980 at 0.05 d, 0.973 at 0.10 d, 0.880 at 0.20 d and 0.733 at 0.30 d; at semi-amplitude 0.10 it is 0.980, 0.980, 0.973, 0.880 and 0.733 respectively; semi-amplitude 0.03 passes 0 by the frozen 0.04 cut (its period-recovery rate is tabulated). Losses at the longer periods come from segments shorter than one cycle (the fixed-period segment fit then has little phase leverage), and at the shortest periods from the 5 to 31 min sampling spacing and exposure smearing.
- **Catalogue checks.** Skydex index (10 arcsec cone via match.py) was run for every vetted diagnostic/passers table entry; matches and separations are in the bundle (catalogue_checks.log / skydex_matches.csv). Any match to another search table row is a position coincidence, not a variable-star identification. VSX and SIMBAD: on-disk bycatch coverage and TAP status are recorded in the catalogue log; queries are reported only where a must-return control returns rows on the same path, otherwise recorded as not checked (bulge/LMC/M13 on-disk VSX tables contain zero rows in the PFAC box, as measured by deepvar). Nothing has been sent to VSX or any other index.

## Inferred

Zero claim-ready pulsators among 2,649 searched stars gives 95 per cent upper limits of 3.0/(2,649 x efficiency): below 0.12 per cent at 0.05 d and below 0.13 per cent at 0.20 d for semi-amplitude 0.20, and below 0.13 per cent at 0.20 d for semi-amplitude 0.10 (full per-configuration table computed from the bundled injection_recovery.csv). The limits say nothing below semi-amplitude 0.04, where most low-amplitude delta Scuti stars live: the catalogue jitter floor (1.3 to 1.7 per cent per point) and the wild-cell artefact population, not photon noise, set that floor. The same wild cells that defeat deepvar and BLS searches also dominate the short-period amplitude tail here (the eight stars reaching amplitude 0.04 are diagnostics or artefacts), so a pixel-level or segment-cleaned catalogue would be needed before low-amplitude pulsators can be censused in this aggregation. Within the stated amplitude range, however, the within-night sequences are genuinely informative: injected 0.03 to 0.30 d sinusoids at amplitude 0.10 to 0.20 are recovered at the tabulated rates through the identical screen and replication rules, and the scrambled ensemble produces no passers, so the real-data zero is a measurement, not a pipeline refusal.

## Confidence

High confidence that no searched star satisfies the frozen short-period claim rules: the screen is applied identically to real, scrambled and injected curves, scrambled controls pass at the same zero rate, and injections at amplitude at least 0.10 pass at high tabulated rates. Moderate confidence in the exact limit percentages, which rest on catalogue-point injections (optimistic at the shortest periods where exposure smearing matters) and on the constant-pool subset used for injections. The amplitude floor (0.04) is a frozen choice stated in the rules, not a measured detection threshold of nature.

## Left out

- The 195 imaging exposures of the full 445-exposure program-1084 index not in the cached 250-exposure set this search reuses (mostly F158/F184 interleaved in the same visits): more within-night points would sharpen the shortest periods.
- Stars outside the frozen deepvar sample (fainter than AB 22, brighter than AB 17, extended, crowded, near edges, or insufficient coverage), periods below 0.02 d or above 0.30 d (the 0.15 to 0.30 d overlap with deepvar is deduped in the bundle), non-sinusoidal pulsators whose power goes to harmonics, and all pulsators with semi-amplitude below 0.04.
- Pixel spot-checks were not triggered (no screen passer); latent predecessors were not re-measured for this search for the reason stated under Measured.
- VSX/SIMBAD coverage is limited to what the catalogue log documents; a known variable among the diagnostics would be flagged only through a working cone path.

## Open questions

- Can a segment-cleaned or pixel-level light-curve aggregation for program 1084 remove the wild-cell population (whole date-filter cells shifted by up to about 100 per cent for individual stars) so that the amplitude floor can drop from 0.04 toward the 1.3 to 1.7 per cent jitter floor, where low-amplitude delta Scuti stars would appear?
- What produces catalogue fluxes that toggle by factors of six between consecutive exposures at constant image flux (rid 819559)? The short-period search adds rid 819559 at 0.051 d to the list of periods such artefacts can masquerade as.
- Would the 195 additional exposures, or forced pixel photometry on the eight amplitude>=0.04 diagnostics, recover any genuine short-period pulsator in this field?
