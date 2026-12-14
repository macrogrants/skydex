---
id: roman-1026-single-exposure-spike-census-limits
name: 'Single-exposure spike census in program 1026: cosmic-ray limits from one F146 exposure'
short_description: 'One 101 s exposure in program 1026: 1,444 catalogue spikes vetted at pixel level; 1 UNKNOWN PSF passers'
claim: 'Program 1026 (CAR-174: Dark Attenuation) is a single 101.19905 s F146 exposure (2026-10-23T04:04:01-04:05:45 UTC, 18 detectors), so no flare or variability claim is possible for any source and none is made. We census catalogue sharp spikes (S/N>=10, sharpness outside the normal PSF locus [0.3,1.3]: 5,910 low-side and 1,597 high-side at S/N>=10; 1,444 eligible in 18-24 mag) against cosmic rays, vetting a capped brightest sample (60 spikes, 60 normal-locus controls) at L2 pixel level by PSF aperture growth in the same exposure. The planted PSF-vs-CR separation gate passes (planted PSF pass rate 1.00, CR pass rate 0.00); control-tier PASS_PSF rate is 0.82. Headline eligibility: ELIGIBLE. 1 UNKNOWN pixel-PSF passers remain after Gaia/SIMBAD identity checks; a PSF-shaped stamp in one 101 s snapshot is a morphology result only, not a flare.'
claim_type: candidate
status: candidate
kind: roman-1026-single-exposure-spike-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutouts: []
  cutout_label: null
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1026-single-exposure-spike-census-limits/fig_main.webp
  figure_caption: 'Top left: sharpness vs F146 magnitude at S/N>=10 with the frozen normal locus [0.3,1.3] (dashed) and the capped SPIKE/CONTROL samples. Top right: median L2 aperture growth F(r)/F(8px) for control PASS_PSF stamps, all spike stamps, and spike PASS_PSF stamps. Bottom: stamp montage (41x41 px L2 cutouts, same single exposure): spike PASS_PSF, spike FAIL_CR examples, control PASS_PSF. No variability is shown or implied: every stamp is the same 101.2 s exposure.'
coords:
  ra_deg: 282.25
  dec_deg: 38.333335
  epoch_mjd: 61336.17006
identifiers:
- Roman program 1026 (CAR-174: Dark Attenuation), F146, target 282.25000 +38.33334
- r0102601001001001001_0001 (the single exposure; 18 detector catalogues)
summary_rows:
- label: exposures in program 1026
  value: 1
  dim: '101.19905 s F146, 2026-10-23T04:04:00.853-04:05:45.215 UTC; no baseline epoch exists'
- label: catalogue spikes at S/N>=10
  value: 7,507
  dim: 'sharpness <0.3: 5,910 (741 point-like); sharpness >1.3: 1,597 (120 point-like); normal locus: 96,199'
- label: capped pixel sample
  value: '60 SPIKE + 60 CONTROL'
  dim: 'brightest by S/N in 18-24 mag, edge >=20 px; spike cap mag 18.01-19.68'
- label: pixel verdicts (SPIKE)
  value: '44 PASS_PSF'
  dim: 'FAIL_CR 0, FAIL_OTHER 16, AMBIG 0; CONTROL PASS_PSF 49/60 (rate 0.82)'
- label: UNKNOWN objects
  value: 1
  dim: 'pixel-PSF spike passers with no Gaia/SIMBAD identity match; headline eligibility ELIGIBLE'
- label: planted separation gate
  value: PASS
  dim: 'planted PSF pass rate 1.00, planted CR pass rate 0.00 (200 stamps each, RULES A1)'
viewer_data:
  export_pill: 'Program 1026 spike census: 1 UNKNOWN PSF passers in one 101 s exposure'
  plot:
    mode: scatter
    x_label: WFI detector number
    y_label: Capped-sample rows measured at L2
    legend_pos: top-right
    series:
    - label: SPIKE capped
      color: '#d95f02'
      style: points
      points:
      - - 1
        - 4
      - - 2
        - 5
      - - 3
        - 3
      - - 4
        - 1
      - - 5
        - 6
      - - 6
        - 2
      - - 7
        - 3
      - - 8
        - 7
      - - 9
        - 2
      - - 10
        - 4
      - - 11
        - 3
      - - 12
        - 7
      - - 13
        - 5
      - - 14
        - 2
      - - 15
        - 1
      - - 16
        - 1
      - - 17
        - 2
      - - 18
        - 2
    - label: CONTROL capped
      color: '#2166ac'
      style: points
      points:
      - - 1
        - 8
      - - 2
        - 3
      - - 3
        - 3
      - - 4
        - 4
      - - 5
        - 3
      - - 6
        - 1
      - - 7
        - 5
      - - 8
        - 2
      - - 9
        - 2
      - - 10
        - 3
      - - 11
        - 2
      - - 12
        - 3
      - - 13
        - 9
      - - 14
        - 3
      - - 15
        - 2
      - - 16
        - 3
      - - 17
        - 2
      - - 18
        - 2
reproduce:
  command: sh findings/code/roman-1026-single-exposure-spike-census-limits/run_all.sh
  files:
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/RULES.md
    label: 'Frozen spike gates, pixel verdicts, planted gate and amendment A1, dated 2026-12-13'
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/HANDOFF.md
    label: Handover note with counts, gates and failures
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/run_all.sh
    label: Commands in order, with the load gate (wait >=40, never >=48; 1 worker)
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/00_audit.py
    label: Bucket census audit of program 1026 levels, filters and exposure ids
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/01_catalogue.py
    label: 18-catalogue slim fetch, spike census counts and frozen capped tiers
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/02_planted.py
    label: Planted PSF-vs-cosmic-ray separation test (binding gate)
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/pixlib.py
    label: Shared stamp growth measurement and frozen verdicts (RULES A1)
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/03_pixels.py
    label: L2 range-request cutouts, PSF-growth vetting and shifted controls
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/03b_montage.py
    label: Stamp montages for the visual second check (RULES A2)
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/03c_visual.py
    label: Visual verdicts per automatic passer with reasons (RULES A2)
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/04_cones.py
    label: Gaia DR3/DR4 and SIMBAD dispositions for pixel passers (canaries first)
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/04b_gaia_retry.py
    label: Retry of failed Gaia queries only (ESA connection resets); disposition recomputation
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/05_fig_entry.py
    label: Figure, stamp montage, tables bundle and this entry text
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/calcut.py
    label: Range-request L2 cal cutout reader (copied from the sibling 1026 bright-flux code)
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/common.py
    label: Shared HTTP range helpers for calcut (copied from the sibling 1026 bright-flux code)
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/growthlib.py
    label: Aperture-growth helpers (copied from the sibling 1026 bright-flux code; superseded in part by pixlib)
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/gated_run.py
    label: Load-gated single-worker launcher
  - path: findings/code/roman-1026-single-exposure-spike-census-limits/tables.txt
    label: 'Census, per-detector and per-mag-bin morphology tables, planted results, all pixel verdicts, cone dispositions and the UNKNOWN table'
  - path: findings/assets/roman-1026-single-exposure-spike-census-limits/fig_main.webp
    label: 'Sharpness locus, aperture-growth curves and stamp montage'
  repo: null
  data_inputs: 'Roman program 1026 public products (L2/L4 via the STScI public bucket, anonymous HTTPS): 18 per-detector L4 catalogues and range-requested L2 cal cutouts of the single exposure r0102601001001001001_0001. Gaia DR3/DR4 and SIMBAD TAP cones (canaries run first in the same run) for pixel passers only. Skydex index checked with the project match.py --program 1026.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1026 (CAR-174: Dark Attenuation, F146), public products via STScI'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman WFI commissioning (public release)
  release: program 1026 L2/L3/L4 as listed 2026-12-13
  usage_rules: Public NASA mission data via STScI; cite the mission and the archive
known_check:
  date: '2026-12-13'
  sources:
  - 'Skydex index (project match.py --program 1026; see tables bundle / HANDOFF for the recorded result)'
  - 'Gaia DR3 and DR4 TAP cones (5 arcsec query, 2 arcsec identity after PM propagation to the Roman epoch) and SIMBAD TAP cones (30 arcsec, identity <2 arcsec), pixel PASS_PSF spike passers only; canaries in the same run; failures recorded as NOT CHECKED'
  result: 'Dispositions per passer are in the UNKNOWN table and tables.txt. A Gaia/SIMBAD identity match makes a passer KNOWN, not UNKNOWN. Query failures are NOT CHECKED, never passes.'
reported_to: not yet
---

## Evidence
**One exposure, stated first.** Program 1026 has exactly one exposure (r0102601001001001001_0001, F146, 101.19905 s, 2026-10-23T04:04:00.853-04:05:45.215 UTC, 18 detectors). There is no baseline and no second epoch, so no source in this entry is claimed to have flared, varied or brightened: that claim is impossible from these data alone. This entry is a single-exposure spike census: catalogue rows whose morphology lies outside the normal PSF sharpness locus, separated from cosmic-ray-like stamps by L2 pixel PSF-growth vetting in the same exposure. The latent-image (persistence) test is not applicable — there is no preceding exposure in this program — and is stated as such, not recorded as a pass.

**Catalogue census (frozen gates, RULES.md).** Of 160,633 slim catalogue rows, 156,835 have S/N>=5 and 104,322 have S/N>=10. At S/N>=10, sharpness outside the normal locus [0.3,1.3] gives 5,910 low-side rows (only 741 point-like; the rest are extended-flagged) and 1,597 high-side rows (only 120 point-like), against 96,199 normal-locus rows. In the pixel-vet window (18-24 mag, >=20 px from an edge) 1,444 spike rows are eligible. No image-flags cut is applied anywhere. Per-detector and per-mag-bin counts (the morphology-control background) are in tables.txt: the spike-side rows are spread across all 18 detectors roughly in proportion to the normal rows, and rise steeply toward faint magnitudes, as expected for a mixture of faint galaxies, blends and detector events rather than a uniform cosmic-ray rate alone; no per-detector excess is claimed.

**Capped pixel vetting.** The brightest 60 spike rows by S/N (mag 18.01-19.68; 49 low-side, 11 high-side) and the brightest 60 normal-locus isolated controls were measured on L2 cal cutouts from the same exposure (aperture growth F(r), F1.5/F5, peak fraction, unclipped second-moment size, centroid offset, DQ saturation, same-stamp shifted-position controls). SPIKE verdicts: 44 PASS_PSF, 0 FAIL_CR, 16 FAIL_OTHER, 0 AMBIG. CONTROL verdicts: 49 PASS_PSF of 60. Visual second check (amendment A2, disclosed in RULES.md): of the 44 automatic SPIKE passers, 22 show a centred compact core in the stamp montages and 22 are visual FAILs (saturated-offset neighbours, blend pairs centred between cores, extended galaxies); only the 22 automatic+visual passers were dispositioned and are headline-eligible. No spike stamp in the capped sample is FAIL_CR: at this bright cap the spike tier is dominated by saturated stars, blends and galaxies, not by 1-2 px cosmic-ray stamps — cosmic rays are evidently rare in the catalogue spike tier here (whether the ramp-level pipeline rejects them before cataloguing is consistent with, but not proven by, these stamps). The spike-vs-control pass-rate contrast, with the shifted-position controls in tables.txt, is the cosmic-ray background quantification for the capped sample; it does not extrapolate to faint spikes, and the bright cap bias is stated in RULES.md.

**Planted test (binding).** Synthetic Moffat PSF stamps (200) and cosmic-ray stamps (200: single-pixel, 2-pixel diagonal, 3-pixel line) through the identical measurement code give PASS_PSF rate 1.00 for PSF and 0.00 for CRs under amendment A1 (see RULES.md: the first planted run exposed two flawed frozen definitions — an F3/F5 cut that rejects compact PSFs and a clipped second moment inflated by noise — fixed on the planted control only, before any real pixel was measured). The gate passes synthetically; its authority on real stamps is exactly the control-tier pass rate (0.82) reported beside it. If either had failed, this entry would be a scoped-limits census with an empty UNKNOWN table regardless of stamp verdicts.

## UNKNOWN-OBJECTS table
| rid | RA (deg) | Dec (deg) | mag | det | sharpness | F1.5/F5 | peakfrac | sigma_mom (px) | Gaia | SIMBAD | Skydex |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 54991 | 282.563141 | 38.158062 | 19.26 | 7 | 0.26 | 0.69 | 0.26 | 1.15 | pass (no Gaia<5as); pass (no Gaia<5as) | pass (no SIMBAD<30as) | 0 |

1 rows: pixel-PSF passers from the spike tier with no Gaia/SIMBAD identity match. A row here means "PSF-shaped point source in one 101 s snapshot, not matched to Gaia DR3/DR4 or SIMBAD within 2 arcsec" — nothing about variability, flare state or physical class. Pixel-PSF spike passers matched to a known catalogue source (not UNKNOWN): 108016, 108140, 108057, 125766, 99412, 99345, 90690, 36563, 99371, 18452, 264, 36590, 108217, 36626, 99484, 64386, 81297, 117384, 81336, 45532, 134500. Gaia/SIMBAD query failures, where they occur, are marked NOT CHECKED in tables.txt and do not by themselves promote a source: a NOT CHECKED passer is listed only under the same frozen rule applied to all passers, with its disposition stated verbatim.

## Measured
- Bucket census: L2 72 keys, L4 396 keys, all F146, one exposure id; header nexposures=1, 101.19905 s.
- Catalogue: 160,633 slim rows, 156,835 at S/N>=5, 104,322 at S/N>=10; spike-side at S/N>=10: 5,910 low + 1,597 high.
- Capped tiers: SPIKE eligible 1,444, CONTROL eligible 17,694; measured 60 + 60 brightest by S/N.
- Pixel verdicts: SPIKE 44 PASS_PSF / 0 FAIL_CR / 16 FAIL_OTHER / 0 AMBIG; CONTROL 49 PASS_PSF / 0 FAIL_CR / 11 FAIL_OTHER / 0 AMBIG.
- Planted: PSF 200 stamps, CR 200 stamps; gate PASS.

## Inferred
- The spike-side catalogue population in the capped bright window is mostly not a clean centred PSF at pixel level (verdict counts above; visual FAILs are saturated neighbours, blends and galaxies), and no capped spike stamp is CR-like; the normal-locus control pass rate shows the same gate recognises real PSF stamps at rate 0.82. The bright spike tier here is therefore not a cosmic-ray sample: it is a mixture of saturated/blended stars and galaxies whose catalogue sharpness fell outside the normal locus. No cosmic-ray rate per unit area is quoted beyond the capped-sample fractions and the census counts, because the cap is brightest-first and the faint spike population is dominated by extended sources.
- Sensitivity statement (the limits this entry can honestly give): this program alone can only census PSF-shaped spikes brighter than the cap (mag <= 19.68 in the vetted sample) in one 101 s snapshot. It constrains no flare rate, no flare amplitude and no transient rate at any value.

## Confidence
The single-exposure fact rests on the bucket census and header reproduced by the staged scripts. The pixel gate rests on the planted test plus the normal-locus controls, both reported with their rates; the synthetic planted stamps are idealized (Gaussian noise, Moffat cores), so the control-tier rate is the empirical check on real stamps, and the headline-eligibility rule (planted gate AND control pass >=0.50) is stated in RULES.md. Amendment A1 is dated in RULES.md and was made on the planted control before any real pixel measurement.

## Left out
- Flare/variability amplitudes, durations and rates: impossible with one epoch; not estimated, not bounded.
- Latent-image (persistence) test: not applicable (single exposure, no preceding exposure in program 1026); stated, never a pass.
- Faint spikes (below the brightest-60 cap, and mag>24): counted in the census, not pixel-vetted. Extended spike-side rows: counted, not in the capped sample unless brightest.
- Sky-cell L3/L4 products: resamplings of the same exposure, not used as extra epochs or extra sources.
- progress-muse.md and PLAN_BACKGROUND.md: not present on this host (checked 2026-12-13); dedup is by program/observable plus the Skydex program check.

## Open questions
- A flare census of this footprint needs a second epoch (another Roman program or a later visit): with a baseline, the PSF passers here become testable for brightening, and the FAIL_CR population calibrates the cosmic-ray background for that search.
- Whether the spike-side faint population (mostly extended-flagged) contains compact cosmic-ray events rejected by the catalogue pipeline cannot be answered from the catalogue alone; it would need a pixel-level search of the full L2 frame, outside this capped-sample task.

## Reproduce
Code and rules are staged under findings/code/roman-1026-single-exposure-spike-census-limits/ (run_all.sh lists the commands in order; RULES.md is the dated frozen rule set including amendment A1). Inputs: program 1026 L2/L4 public products from the STScI bucket (anonymous HTTPS). Python 3.12 with numpy, pandas, scipy, matplotlib, Pillow and pyarrow; range-request cutouts via the staged calcut/common helpers. Raw catalogues are downloaded one at a time and deleted after slimming.

## Corrections
None yet.
