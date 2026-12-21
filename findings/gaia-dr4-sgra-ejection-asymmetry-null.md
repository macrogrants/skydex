---
id: gaia-dr4-sgra-ejection-asymmetry-null
name: "Gaia DR4 forward/backward test for ejection from Sgr A*: calibrated null"
short_description: "Gaia DR4 stars do not trace back to the Galactic Centre more often than they head toward it"
claim: "Among 13,172 screened Gaia DR4 6D stars with parallax S/N >= 5 and v_GC >= 300 km/s, the number tracing back to within 1 kpc of Sgr A* (1,718) does not exceed the number heading toward it (1,874; asymmetry -0.043), and the fast-star lean (34 vs 15 at >= 450 km/s) is set entirely by the sign of the Gaia RVS velocity; three stable-RV stars remain weak candidates."
claim_type: null-result
kind: hypervelocity-star-ejection-asymmetry
uat:
  - "Hypervelocity stars"
  - "Galactic center"
  - "Stellar kinematics"
moving: false
hunt: galactic-centre-cluster-hvs
discoverer: "Derek Gathright (@derek), with Claude (Anthropic)"
discovered_date: "2026-12-17"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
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
  - "Gaia DR4 4043921067455961984"
  - "Gaia DR4 4110726942902961024"
  - "Gaia DR4 4108013799255567744"
summary_rows:
  - label: all stars, back vs forward (1 kpc)
    value: "1,718 vs 1,874"
    dim: "asymmetry -0.043 (-0.076 to -0.011)"
  - label: fast stars (>= 450 km/s, 2,000 draws)
    value: "34 vs 15"
    dim: "set by RV sign: 34/34 outbound have RV < 0"
  - label: no-ejection mock sky
    value: "252 vs 238"
    dim: "asymmetry +0.03"
  - label: fake ejecta recovered
    value: "33%"
    dim: "95% range 30-36%; 8% leak the wrong way"
viewer_data:
  plot:
    mode: scatter
    x_label: "Galactocentric speed bin centre (km/s)"
    y_label: "Asymmetry A = (back - forward)/(back + forward)"
    y_ref: 0
    series:
      - label: "Real sky"
        points:
          - [375, -0.050, 0.033]
          - [525, 0.32, 0.255]
      - label: "No-ejection mock sky"
        points:
          - [375, 0.035, 0.095]
          - [525, -0.049, 0.25]
reproduce:
  command: "see findings/code/gaia-dr4-sgra-ejection-asymmetry-null/README.md"
  files:
    - path: findings/code/gaia-dr4-sgra-ejection-asymmetry-null/README.md
      label: Steps to rebuild the sample and every number
    - path: findings/code/gaia-dr4-sgra-ejection-asymmetry-null/orbits.py
      label: Galactocentric to galpy conversion and closest-approach helper
    - path: findings/code/gaia-dr4-sgra-ejection-asymmetry-null/screen.py
      label: Median-orbit screen, forward and backward
    - path: findings/code/gaia-dr4-sgra-ejection-asymmetry-null/draws.py
      label: Hit probabilities from Gaia-covariance draws (optional rotating bar)
    - path: findings/code/gaia-dr4-sgra-ejection-asymmetry-null/mock_build.py
      label: No-ejection mock sky
    - path: findings/code/gaia-dr4-sgra-ejection-asymmetry-null/inject_build.py
      label: Fake ejecta and fake infall injections
    - path: findings/code/gaia-dr4-sgra-ejection-asymmetry-null/seven_strict_stars.csv
      label: The 7 strict-test stars with hit probabilities
  repo: null
  data_inputs: "ESA Gaia DR4 TAP: gaiadr4.gaia_source (12 source_id slices, queried 2026-12-17) and gaiadr4.all_source_rvs for the 7 stars"
credit:
  observed_by: "ESA Gaia DR4 (astrometry and RVS velocities)"
  measured_by: "Derek Gathright and Claude (Anthropic)"
  found_by: "Derek Gathright and Claude (Anthropic); hunt requested by Josh Bloom"
data:
  survey: "Gaia"
  release: "DR4"
  usage_rules: "Public Gaia DR4 archive data"
known_check:
  date: "2026-12-17"
  sources:
    - "skydex.org/llms.txt and the hunt page (none of the 7 stars listed)"
    - "Gaia DR4 all_source_rvs (ESA TAP)"
    - "VizieR CfA mirror (Gaia DR3, 2MASS, APOGEE DR17, GALAH DR3)"
  result: "The CfA VizieR mirror returned only a 2MASS and Gaia DR3 match for 3 of the 7 stars (including 4043921067455961984 = 2MASS J18023495-3112463), with no ejection literature; it returned empty answers for the other four, including leads 4110726942902961024 and 4108013799255567744, which looks like a mirror failure rather than absence. SIMBAD at CfA did not connect and the Strasbourg copies gave 404 or dropped, so literature status is unchecked for those four. SDSS-V DR20 was not checked and arXiv was not searched by position."
reported_to: "not yet"
---

## Plain-language summary
If stars were being thrown out of the Milky Way's centre, more should trace back to it than are falling toward it. Using Gaia DR4 we find no such excess, and the tentative lean among the fastest stars comes from the sign of a single velocity measurement.

## Introduction
Earlier Skydex entries name individual stars that trace back to Sgr A*, but none measures how often an unrelated fast star would do so by chance. This entry calibrates that chance level with a time-reversal test.

## Methods
We took 56,956 Gaia DR4 stars with RVS velocities, parallax S/N >= 5 after the DR4 bias correction and v_GC >= 300 km/s, integrated Gaia-covariance draws backward and forward 100 Myr in McMillan17, and counted stars with hit probability >= 0.8 within 1 kpc of Sgr A* each way (13,172 screened). A no-ejection mock sky (each star's orbit moved by a random time, then re-observed with its own errors), a rotating bar, 974 fake ejecta and 958 fake infall stars set the controls; S5-HVS1 with its published velocity was the benchmark.

## Results
The preregistered all-star test gives 1,718 back versus 1,874 forward (asymmetry -0.043); the mock sky gives 252 versus 238, and fake ejecta are recovered 33% of the time (95% range 30-36%) with 8% leaking the wrong way. At >= 450 km/s, 34 stars trace back and 15 head in (raw p = 0.009, about 0.06 after 6 splits; 7 versus 0 at 0.5 kpc), but all 34 outbound stars have negative RVS velocity and all 15 inbound have positive, a bar changes no hit count, and 4 of the 7 strict-test stars have unreliable or variable Gaia RVs. Gaia DR4 4043921067455961984, 4110726942902961024 and 4108013799255567744 have stable RVS velocities of -440 to -490 km/s and remain weak candidates.

## Discussion
The search is limited to nearby, bright stars: S5-HVS1 is recovered in speed (1,808 km/s) but not in origin (hit probability 0.21) because its parallax is 1.5 sigma, so distant hypervelocity stars are untested, and a stronger or faster bar was not tried. The decisive next check is an independent spectrum of the three stable stars (APOGEE or SDSS-V in the inner Galaxy) to test whether Gaia RVS velocities of 400+ km/s are unbiased; the catalogue lookups for leads 4110726942902961024 and 4108013799255567744 also need repeating on a working mirror. Fake ejecta were injected from Sgr A* alone; cluster origins were not searched.
