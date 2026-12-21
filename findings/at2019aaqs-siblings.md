---
id: at2019aaqs-siblings
name: AT 2019aaqs / ZTF19aahufts
batch_count: null
short_description: Two possible supernovae three years apart under one transient identifier
claim: The two ZTF outbursts are candidate sibling supernovae in SDSS J085505.12+370129.7. Only the 2022 event favors Type Ia in our main template comparison.
claim_type: recovery
kind: Supernova sibling candidate
moving: false
discoverer: '@dongdimianlyu'
discovered_date: '2026-12-15'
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
  ra_deg: 133.7712431
  dec_deg: 37.0249747
  epoch_mjd: 59874.5
identifiers:
- ZTF19aahufts
- AT 2019aaqs
- SDSS J085505.12+370129.7
summary_rows: []
viewer_data:
  plot:
    mode: scatter
    x_label: Days from window center
    y_label: Nightly r flux (µJy)
    series:
    - label: 2019 r
      points:
      - - -13.261
        - 25.83
        - 5.85
      - - 0.712
        - 118.31
        - 5.63
      - - 4.713
        - 89.35
        - 8.05
      - - 12.839
        - 83.3
        - 16.36
      - - 25.694
        - 55.87
        - 4.44
      - - 40.653
        - 84.44
        - 22.82
    - label: 2022 r
      points:
      - - -12.051
        - 9.9
        - 9.61
      - - -10.002
        - 29.54
        - 8.76
      - - -8.999
        - 43.98
        - 7.6
      - - -6.996
        - 48.75
        - 7.33
      - - -5.043
        - 68.54
        - 12.05
      - - -1.088
        - 75.01
        - 11.41
      - - -0.049
        - 80.97
        - 6.96
      - - 0.975
        - 122.21
        - 6.03
      - - 1.996
        - 107.51
        - 5.29
      - - 3.986
        - 119.83
        - 8.32
      - - 5.991
        - 107.59
        - 5.54
      - - 6.971
        - 95.06
        - 6.81
      - - 7.967
        - 108.86
        - 6.97
      - - 9.99
        - 98.95
        - 8.45
      - - 15.966
        - 54.41
        - 7.49
      - - 17.006
        - 49.66
        - 5.55
      - - 20.986
        - 47.16
        - 9.9
      - - 22.889
        - 48.05
        - 9.28
      - - 23.822
        - 55.63
        - 19.43
      - - 28.008
        - 50.61
        - 7.02
      - - 28.996
        - 42.76
        - 4.65
      - - 29.948
        - 33.67
        - 6.96
      - - 30.938
        - 40.66
        - 5.07
      - - 31.972
        - 42.28
        - 4.77
      - - 33.918
        - 38.76
        - 4.91
      - - 35.937
        - 43.55
        - 7.27
      - - 36.908
        - 40.26
        - 4.39
      - - 37.97
        - 30.8
        - 4.54
reproduce:
  command: python3 findings/code/at2019aaqs-siblings/check.py
  files:
  - path: findings/code/at2019aaqs-siblings/check.py
    label: check.py
  - path: findings/code/at2019aaqs-siblings/compare.py
    label: compare.py
  - path: findings/code/at2019aaqs-siblings/extra.csv
    label: extra.csv
  - path: findings/code/at2019aaqs-siblings/fetch.py
    label: fetch.py
  - path: findings/code/at2019aaqs-siblings/images.csv
    label: images.csv
  - path: findings/code/at2019aaqs-siblings/local.py
    label: local.py
  - path: findings/code/at2019aaqs-siblings/locations.py
    label: locations.py
  - path: findings/code/at2019aaqs-siblings/models.csv
    label: models.csv
  - path: findings/code/at2019aaqs-siblings/models.py
    label: models.py
  - path: findings/code/at2019aaqs-siblings/otherpairs.csv
    label: otherpairs.csv
  - path: findings/code/at2019aaqs-siblings/pairs.csv
    label: pairs.csv
  - path: findings/code/at2019aaqs-siblings/photometry.csv
    label: photometry.csv
  - path: findings/code/at2019aaqs-siblings/sim.csv
    label: sim.csv
  - path: findings/code/at2019aaqs-siblings/urls.csv
    label: urls.csv
  - path: findings/code/at2019aaqs-siblings/validate.py
    label: validate.py
  data_inputs: ZTF IRSA cutout queries in urls.csv and ZTF19aahufts in unknown_sources.zip (Zenodo 21628415). Use numpy, pandas and scipy. For optional
    full reruns in the code directory install astropy, requests and sncosmo. Run fetch.py, local.py, locations.py and validate.py in order for pixels. Run
    compare.py for template fits. Finish with check.py.
credit:
  observed_by: Zwicky Transient Facility and SDSS
  measured_by: Anilkumar et al. (forced photometry), @dongdimianlyu with OpenAI Codex (reanalysis)
  found_by: ZTF (original alerts), @dongdimianlyu with OpenAI Codex (candidate pairing)
data:
  survey: ZTF, SDSS
  release: IRSA ZTF science images, SDSS DR17, Zenodo 21628415
  usage_rules: Derived measurements only. Photometry adapted from Anilkumar et al. https://doi.org/10.5281/zenodo.21628415 under https://creativecommons.org/licenses/by/4.0/
    with baseline and error adjustments.
known_check:
  date: '2026-12-19'
  sources:
  - SkyDex
  - ZTF BTS
  - ALeRCE
  - Fink
  - Lasair
  - TNS discovery report
  - SDSS
  - arXiv
  result: SkyDex index checked Dec 19. Earlier archive and literature checks found the transient and a combined-history Ia suggestion. No prior pairing
    located. Direct TNS and WISeREP checks incomplete. Priority unknown.
reported_to: not yet
uat:
- Supernovae
- Type Ia supernovae
---

## Plain-language summary

One ZTF identifier covers two flashes almost four years apart. Their light appears to come from slightly different places, raising the possibility that two stars exploded in the same galaxy.

## Introduction

The [2019 designation](https://www.wis-tns.org/object/2019aaqs/discovery-cert) covers a [2022 peak](https://lasair-ztf.lsst.ac.uk/objects/ZTF19aahufts/) as well. [ALeRCE](https://api.alerce.online/ztf/v1/objects/ZTF19aahufts/probabilities) already ranks Type Ia first for the combined history. We investigate whether the events are distinct.

## Methods

We selected this object for two isolated blue peaks among 6,030 [unclassified light curves](https://doi.org/10.5281/zenodo.21628415). At the projected [host redshift](https://data.sdss.org/sas/dr17/sdss/spectro/redux/26/spectra/lite/0935/spec-0935-52643-0494.fits) of 0.087956 ± 0.000012, we compared the Hsiao Ia template with 18 core-collapse templates allowing timing, stretch, brightness and color to vary. We subtracted quiet ZTF images after matching point spread functions using at least four comparison sources, then combined offsets by night, field and filter.

## Results

The 2022 position lies 0.63″ northwest of the 2019 position, versus 0.46″ from survey difference images using overlapping observations. Fixed-position injections into 19 resampled quiet frames gave 0.12″ east and 0.09″ north scatter with a maximum separation of 0.394″ across 36 dependent contrasts. The 2022 weighted residual sums favor Ia (50.97 versus 77.40 over 67 nightly band measurements), while 2019 favors a Type II template (3.28 versus 14.02 over only 11 measurements).

## Discussion

Six of six 2019 nights and seven of eight 2022 nights favor their respective fitted sites, but shared references and site selection compromise independence (nominal Fisher p = 0.00466, Bonferroni-adjusted p = 1 across 6,030 targets). Registration errors, a nuclear flare or chance alignment remain possible. Independent archival imaging could test the displacement and event spectra could establish types and redshifts. Neither was recovered here.

The graph uses nightly medians relative to MJD 58521.5 and 59872.5. Bars show median adjusted exposure errors.
