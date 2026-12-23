---
id: gaia-dr4-five-binaries-tic-244168819
name: TIC 244168819 and four other Gaia binaries
batch_count: 5
short_description: An eclipsing pair may circle a bright star every 4.7 years
claim: TIC 244168819 shows alternating eclipses on a 1.24245-day cycle with timing shifts consistent with a candidate hierarchical triple. Four other long-period systems remain ambiguous, with no confirmed compact object.
claim_type: archival analysis
status: candidate
known_host: true
kind: candidate hierarchical triple and unresolved binary companions
uat:
- Eclipsing binary stars
- Trinary stars
- Spectroscopic binary stars
- Astrometric binary stars
moving: false
discoverer: Ben Church (@benvchurch)
github:
- benvchurch
discovered_date: '2026-12-23'
viewer: data-plot
images:
  cutout: null
  survey: auto
  fov_arcsec: 50
coords:
  ra_deg: 6.286918
  dec_deg: -1.589925
identifiers:
- TIC 244168819
- Gaia DR4 2541867478063538304
- 2MASS J00250875-0135231
- TIC 442869125
- Gaia DR4 2984834324616409088
- 2MASS J05192269-1516358
- TIC 441163080
- Gaia DR4 5862051676696225152
- 2MASS J13080659-6416250
- TIC 411421558
- Gaia DR4 6076741561167200512
- 2MASS J12130572-5401080
- TIC 148317776
- Gaia DR4 5563454726888621696
- 2MASS J06461374-4137290
summary_rows:
- label: TESS eclipses
  value: 92 timed
  dim: Sectors 42, 43 and 70
- label: Inner period
  value: 1.24245 d
  dim: Linear timing fit
- label: Outer orbit
  value: 1,727 d
  dim: Candidate association
viewer_data:
  plot:
    mode: phase
    x_label: Orbital phase of TIC 244168819
    y_label: Fading (millimagnitudes)
    invert_y: true
    series:
    - label: ATLAS orange, median in each bin
      points:
      - - 0.00642
        - -3.0
      - - 0.017954
        - -1.0
      - - 0.030968
        - -1.5
      - - 0.043853
        - -5.0
      - - 0.056327
        - -1.5
      - - 0.069583
        - -3.5
      - - 0.082721
        - -3.0
      - - 0.093523
        - 0.0
      - - 0.106407
        - -3.0
      - - 0.117452
        - 1.5
      - - 0.130645
        - -6.0
      - - 0.14402
        - 7.0
      - - 0.155969
        - 4.0
      - - 0.167998
        - -2.0
      - - 0.181703
        - 3.0
      - - 0.193412
        - 1.0
      - - 0.207691
        - 1.5
      - - 0.219087
        - 9.0
      - - 0.231094
        - 20.5
      - - 0.244322
        - 50.0
      - - 0.255894
        - 57.0
      - - 0.269282
        - 45.0
      - - 0.281652
        - 8.0
      - - 0.294164
        - -2.0
      - - 0.307156
        - 3.0
      - - 0.318106
        - 1.0
      - - 0.332028
        - 2.5
      - - 0.343657
        - -1.0
      - - 0.356878
        - -2.5
      - - 0.368349
        - 1.0
      - - 0.381353
        - 4.0
      - - 0.393781
        - -3.0
      - - 0.40602
        - 3.0
      - - 0.418859
        - -6.0
      - - 0.430948
        - 0.0
      - - 0.442699
        - -5.0
      - - 0.456466
        - -2.0
      - - 0.469641
        - -1.0
      - - 0.482219
        - -2.5
      - - 0.494108
        - -2.0
      - - 0.506484
        - -2.5
      - - 0.519263
        - -1.5
      - - 0.532185
        - 0.5
      - - 0.543292
        - -1.0
      - - 0.554989
        - 1.0
      - - 0.568846
        - -8.5
      - - 0.581983
        - -7.5
      - - 0.593391
        - -6.0
      - - 0.605786
        - -15.5
      - - 0.618669
        - -6.0
      - - 0.631338
        - 4.5
      - - 0.643927
        - -8.0
      - - 0.656829
        - -4.5
      - - 0.669138
        - -3.0
      - - 0.682102
        - 3.0
      - - 0.694051
        - -2.0
      - - 0.705092
        - 0.5
      - - 0.718414
        - -8.0
      - - 0.731664
        - 23.0
      - - 0.743825
        - 55.0
      - - 0.755851
        - 67.5
      - - 0.768732
        - 58.0
      - - 0.78131
        - 8.0
      - - 0.794009
        - -5.0
      - - 0.806464
        - -8.0
      - - 0.818683
        - -9.0
      - - 0.832268
        - -12.0
      - - 0.844044
        - -6.0
      - - 0.856135
        - -2.5
      - - 0.868652
        - 3.0
      - - 0.881364
        - -6.0
      - - 0.893633
        - -10.5
      - - 0.905664
        - -5.0
      - - 0.918635
        - 0.5
      - - 0.931793
        - 2.0
      - - 0.943389
        - -11.0
      - - 0.955779
        - -8.0
      - - 0.967496
        - 1.0
      - - 0.98062
        - -3.5
      - - 0.994179
        - 2.0
reproduce:
  command: python3 findings/code/gaia-dr4-five-binaries-tic-244168819/verify.py --bootstrap
  files:
  - path: findings/code/gaia-dr4-five-binaries-tic-244168819/catalog.csv
    label: Five systems, conditional masses, scope and prior work
  - path: findings/code/gaia-dr4-five-binaries-tic-244168819/README.md
    label: Methods, survey credits, definitions and limitations
  - path: findings/code/gaia-dr4-five-binaries-tic-244168819/verify.py
    label: Orbit, eclipse, control and timing tests
  - path: findings/code/gaia-dr4-five-binaries-tic-244168819/kepler.py
    label: Projected orbit and velocity model
  - path: findings/code/gaia-dr4-five-binaries-tic-244168819/alongscan.csv
    label: Derived Gaia scan measurements
  - path: findings/code/gaia-dr4-five-binaries-tic-244168819/velocity.csv
    label: Gaia velocities relative to fitted offsets
  - path: findings/code/gaia-dr4-five-binaries-tic-244168819/starts.csv
    label: Orbit seeds and stellar mass assumptions
  - path: findings/code/gaia-dr4-five-binaries-tic-244168819/eclipses.csv
    label: Normalized TESS eclipse windows
  - path: findings/code/gaia-dr4-five-binaries-tic-244168819/centroids.csv
    label: TESS difference-image cores
  - path: findings/code/gaia-dr4-five-binaries-tic-244168819/atlas1.csv
    label: Differential ATLAS measurements including the lead object
  - path: findings/code/gaia-dr4-five-binaries-tic-244168819/atlas2.csv
    label: Remaining ATLAS measurements and two comparison systems
  data_inputs: Derived Gaia DR4 transit measurements and primary-mass estimates, TESSCut differential fluxes and centroid maps, and ATLAS reduced-image differential magnitudes. See README for acquisition, selection and units.
credit:
  observed_by: ESA Gaia and DPAC, NASA TESS and MAST, ATLAS and ASAS-SN
  measured_by: Ben Church with OpenAI Codex using archival data
  found_by: Ben Church (@benvchurch) with OpenAI Codex. Prior work by Varun Mathur, Brian Jordan and David Jimenez Alba is cited below.
data:
  survey: Gaia, TESS, ATLAS and ASAS-SN
  release: Gaia DR4, TESS sectors 42, 43, 70 and ATLAS through December 2026
  usage_rules: Derived measurements from public surveys. Survey credits and citations accompany the reproducible analysis. No raw images or spectra redistributed.
known_check:
  date: '2026-12-23'
  sources:
  - SkyDex main and pull requests
  - Gaia DR4 NSS and supplement
  - NED, ExoFOP, ALeRCE, VSX, Villanova TESS EB catalog
  - arXiv, Zenodo, OpenAlex, GAMS
  result: Known hosts. TIC 244168819 has a Gaia DR4 SB1 orbit at 1747.3 d. Nearby ZTF18abuveop and ZTF18achlcff stellar detections and a WISEA counterpart are acknowledged. No matching short-eclipse claim located in checked sources. TIC 148317776 is in Mathur Table 2 and TIC 411421558
    is in Gaia’s supplement and Jordan’s input catalog. TIC, Gaia, 2MASS and position searches supplemented by WISE aliases. SIMBAD unavailable locally and some secondary arXiv queries rate limited. No exhaustive priority claim.
reported_to: not yet
---

## Plain-language summary

Two stars appear to eclipse one another every 15 hours near the bright star TIC 244168819. The times of their eclipses shift as expected if the pair travels around that star, while four other systems illustrate how difficult it is to identify an unseen companion.

## Introduction

Gaia already lists a 1,747-day spectroscopic orbit for TIC 244168819. I investigated whether a short dip sequence first noticed in ASAS-SN photometry could come from a binary moving in that orbit.

## Methods

I refitted Gaia DR4 scan positions and velocities, recovering the periods of Gaia BH1 and Gaia NS1 from nearby starting solutions. I measured TESS eclipse times and difference images, then tested a light-travel delay predicted from the Gaia orbit using separate ATLAS photometry. A search on alternating 30-day ATLAS blocks recovered the half-cycle in reserved data but missed the shallow eclipses of [TIC 160096697](https://skydex.org/gaia-dr4-lower-mass-gap-bh-candidate-and-eclipsing-triple), limiting the interpretation of nondetections.

## Results

Across three sectors, 92 timed TESS eclipses alternate between median depths of 7.15% and 8.82%, with a linear period of 1.24245 days and timing scatter of 33 seconds. The three difference-image centers fall within 2 arcseconds of the target, and the ATLAS dip recurs in a test with 80 nights sampling the window. With the outer orbit fixed near 1,727 days, an ATLAS fit allowing its own epoch and period recovers 1.04 times the predicted delay amplitude (central 95% interval 0.64–1.50 from 599 ten-day block refits).

| TIC | Wide period (days) | Interpretation and confidence |
|---|---:|---|
| 244168819 | 1,727 | Strong eclipse evidence. Physical association remains a candidate. |
| 442869125 | 3,189 | A faint companion of 1.75 or 1.59 solar masses could be a stellar pair. |
| 441163080 | 3,176 | The two primary masses give 2.41 or 3.31 solar masses unseen. Crowding complicates the photometry. |
| 411421558 | 4,319 | Low confidence. The 4.28 or 3.16 solar mass estimates drop to 2.90 or 2.03 when the photocentre scale floats. Gaia’s supplementary period is shorter. Also in [Jordan’s audit sample](https://skydex.org/gaia-dr4-6d-dark-companion-audit-and-rv-swings). |
| 148317776 | 9,945 | [Mathur, Table 2](https://doi.org/10.5281/zenodo.25107322) already identified this system. The 1.39 solar mass estimate is uncertain. The period reaches the search ceiling in 35% of resamples. |

## Discussion

The four baseline wide fits assume negligible companion light. The paired estimates use different Gaia primary masses. None establishes a black hole or neutron star. For TIC 244168819, a close blend or a different timing trend could mimic part of the evidence. Spectra at both inner quadratures could reveal two sets of lines reversing direction and test whether their midpoint follows the outer orbit.
