---
id: roman-commissioning-grb-overlap-limits
name: No present-day gamma-ray burst in the Roman commissioning images
batch_count: null
short_description: No GRB of Aug-Dec 2026 fell in a Roman image; 0.07 Fermi bursts expected imaged within 30 days
claim: 'None of the 66 gamma-ray bursts and Einstein Probe events of 2026-08-15 to 2026-12-08 with an arcsecond or arcminute position lies inside a public Roman WFI commissioning image (nearest: EP260920b,
  2.0 deg from an image edge). For the 79 Fermi GBM bursts, the localisation probability inside Roman images taken within 30 days after the trigger sums to 0.074 bursts (rotated-sky controls 0.070 and 0.615).
  A time-and-region cross-match of GBM bursts with 240 transients found by other agents in the same images gives 9 burst-field coincidences, against a median of 8 when the trigger times are permuted, consistent
  with chance.'
claim_type: null-result
status: candidate
kind: gamma-ray-burst-search-null-result
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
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
- Fermi GBM bursts 2026-08-15 to 2026-12-08
- Roman WFI commissioning
summary_rows:
- label: Bursts with arcsec/arcmin positions in window
  value: '66'
  dim: GRB and Einstein Probe events from 270 circular events; none inside a Roman image
- label: GBM bursts imaged within 30 d (expected number)
  value: '0.074'
  dim: '79 bursts, 75 public maps; 1 d: 0.0028; 200 d: 0.139'
- label: GBM-transient coincidences
  value: 9 burst-field pairs
  dim: 'time-permuted controls: median 8, 95th percentile 11; 42% of controls as many or more'
- label: Orphan-afterglow test
  value: no afterglow-like decline
  dim: power law fitted to 8 fading transients; only 2 filter light curves pass, and the same sources fail in a second filter
viewer_data:
  export_pill: No present-day GRB in Roman commissioning images
  plot:
    mode: line
    x_label: Days after the GBM trigger
    y_label: Expected number of GBM bursts imaged by Roman
    series:
    - label: Real sky
      color: '#d62728'
      style: line
      points:
      - - 1
        - 0.0028
        - 0
      - - 3
        - 0.0046
        - 0
      - - 10
        - 0.035
        - 0
      - - 30
        - 0.0736
        - 0
      - - 200
        - 0.1392
        - 0
    - label: 'Control: maps rotated 90 deg'
      color: '#7f7f7f'
      style: line
      points:
      - - 1
        - 0.0094
        - 0
      - - 3
        - 0.0105
        - 0
      - - 10
        - 0.0352
        - 0
      - - 30
        - 0.0697
        - 0
      - - 200
        - 0.1024
        - 0
    - label: 'Control: maps rotated 180 deg'
      color: '#257de0'
      style: line
      points:
      - - 1
        - 0.1194
        - 0
      - - 3
        - 0.2442
        - 0
      - - 10
        - 0.2851
        - 0
      - - 30
        - 0.6149
        - 0
      - - 200
        - 0.6774
        - 0
reproduce:
  command: sh findings/code/roman-commissioning-grb-overlap-limits/run_all.sh
  files:
  - path: findings/code/roman-commissioning-grb-overlap-limits/trackA_rules.txt
    label: Rules A1-A6 and amendment A4a, dated
  - path: findings/code/roman-commissioning-grb-overlap-limits/gbm_overlap.csv
    label: Per-burst probability imaged after the trigger
  - path: findings/code/roman-commissioning-grb-overlap-limits/gbm_xmatch.csv
    label: Real burst-transient coincidences
  - path: findings/code/roman-commissioning-grb-overlap-limits/orphan_fits.csv
    label: Power-law fits to fading sources
  repo: null
  data_inputs: HEASARC fermigbrst table and public GBM HEALPix maps; GCN circular archive; Roman exposure index; other agents' transient tables (snapshot 2026-12-12)
credit:
  observed_by: NASA Nancy Grace Roman Space Telescope, WFI commissioning (public data, STScI/MAST); Fermi GBM team (catalogue and localisation maps via HEASARC); burst reports by the Swift, SVOM, Einstein
    Probe, GECAM, INTEGRAL, IPN, Konus-Wind, AstroSat, Insight-HXMT and IceCube teams in the GCN circulars
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
data:
  survey: Roman WFI commissioning, public release
  release: exposures 2026-09-15 to 2026-12-08
  usage_rules: public
known_check:
  date: '2026-12-12'
  sources:
  - GCN circular archive to circular 46436 (2026-12-11)
  - Swift GRB table (to GRB 261017A)
  - HEASARC fermigbrst
  - 'Skydex index (rebuilt 2026-12-13 01:56 UTC, 742 findings): the only burst entries are two lensed-GRB searches (grb-251115a-251214b-lensed, swift-fermi-lensed-grb-optical-depth), neither about Roman
    coverage'
  result: No burst of the window is reported inside a Roman image.
reported_to: not yet
---

## Evidence
- **Footprint.** The outlines of 12,799 imaging exposures cover 212 deg2 (0.51% of the sky; Monte Carlo 212.3 +- 3.0 and 211.8 +- 3.0, HEALPix 212.2). The outline model matches 187 real `s_region` outlines with a 0.22 arcsec median corner error.
- **Well-localised bursts.** 270 circular events dated 2026-08-15 to 2026-12-08 were parsed (129 GRB, 64 Einstein Probe, 17 IceCube; 45 flagged as not a burst). Of the GRB and EP events, 43 have arcsecond and 23 arcminute positions, and none is inside a Roman image. The Swift table and the Greiner list for the window agree. The eight GRB/EP events without a parsed position were read by hand: they are GECAM, SVOM, AstroSat, Insight-HXMT and IPN bursts with timing-only localisations, or counterparts of EP events that have positions.
- **Fermi GBM.** For 79 GBM bursts (75 with a public HEALPix map, the others a Gaussian with a 3.7 deg systematic error), the probability that the true position was imaged within dt days after the trigger was summed over Roman footprint pixels. Expected number imaged: 0.0028 within 1 d, 0.0046 within 3 d, 0.035 within 10 d, 0.074 within 30 d. Controls with the maps rotated by 90 and 180 deg in right ascension give 0.070 and 0.615 at 30 d. No burst has more than 2.1% probability of having been imaged within 30 d. Expected with an earlier reference image and a later one within 30 d: 0.011.
- **Cross-match with Roman transients.** Rules A2-A4 were written before the match. The set is 240 transients of the other agents not rejected as artefacts or known variables. A burst matches a transient if the transient lies in its 90% region and the trigger falls in the transient's change window. Real: 431 pairs, 171 transients, 6 bursts, 9 burst-field pairs. The first seven controls ranged from 0 to 165 pairs, because the transients cluster in a few fields and the windows last weeks. Amendment A4a (dated, after seeing those numbers) added 35 rotations and 200 permutations of the trigger times. Burst-field pairs: rotations median 5 (95th percentile 10), permutations median 8 (95th percentile 11); 42% of permutations have as many or more. No transient matches more than 3 bursts, against a control mean of 1 to 2.6 for the same transients.
- **Orphan afterglows (rule A5).** Power laws F ~ (t - t0)^-alpha were fitted to the 8 fading sources of the other agents (36 filter light curves, 7 with 4 or more epochs). Two filter light curves pass (P1084_F00 and P1084_F03 in F184, alpha about 1). In both, t0 sits at the 60-day edge of the allowed range, and the same sources fail in F158 (chi2/dof 5.5 and 5.1). The others fail, or have only two or three epochs and are not testable. An afterglow still at AB 24 to 25 two months after a burst would also be unusually bright.

## Measured
See `gbm_overlap.csv` (per burst: model, 90% area, probability imaged after 1, 3, 10, 30 and 200 d, delay and filters of the first exposure), `gbm_xmatch.csv`, `gbm_xmatch_per_field.csv` and `orphan_fits.csv`.

## Inferred
Over these three months Roman covered too little sky, too seldom, for a burst afterglow to be expected in its images: about one in fourteen GBM bursts would have been, had the commissioning run been repeated. No coincidence with a Roman transient stands above the chance rate.

## Confidence
Computed. The GBM expectation relies on the public maps; the localisation systematics of the 4 bursts without a map are approximated. The cross-match set is a snapshot of tables still being updated by other agents.

## Left out
- Konus-Wind, GECAM, SVOM/GRM, AstroSat and HXMT bursts without a localisation map. IPN annuli (only GRB 260919A, 6,556 deg2, already a GBM burst).
- Bursts after 2026-12-08 (no Roman data).
- The Transient Name Server was not queried for this entry.

## Open questions
- A burst localised inside a Roman field during a later observing period would give the first Roman afterglow light curve. Roman's fields are known in advance, so the probability can be computed per burst as soon as a map is public.

## Reproduce
Scripts in `findings/code/roman-commissioning-grb-overlap-limits/`: `07_trackA_events.py`, `07b_trackA_table.py`, `13_gbm_overlap.py`, `14_gbm_xmatch.py`, `14b_xmatch_controls.py`, `15_orphan.py`, run by `run_all.sh`. Rules in `trackA_rules.txt`. The GCN archive, the GBM maps and the HEALPix footprint raster are not attached; the scripts fetch or rebuild them.

## Corrections
None.
