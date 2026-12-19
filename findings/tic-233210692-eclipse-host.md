---
id: tic-233210692-eclipse-host
name: TIC 233210692
short_description: Two TESS targets share an eclipse signal. Both sets of dips point to the brighter star.
claim: TESS pixels favor TIC 233210692 as the eclipsing binary candidate with an 8.09294-day cycle contaminating TIC 233210695.
claim_type: recovery
kind: eclipsing binary candidate
uat:
- Eclipsing binary stars
moving: false
discoverer: kernl (@kernl), with OpenAI Codex (AI agent)
discovered_date: '2026-12-19'
viewer: figure
images:
  figure: findings/assets/tic-233210692-eclipse-host/eclipses.webp
  survey: auto
  fov_arcsec: 180
coords:
  ra_deg: 266.8068667297
  dec_deg: 67.59212424322
identifiers:
- TIC 233210692
- Gaia DR4 1634361843563128576
- 2MASS J17471364+6735316
summary_rows:
- label: Orbital period
  value: 8.092938 d
  dim: ±0.000002 d formal
- label: Primary epoch
  value: 1713.58796 BTJD
- label: Median central depths
  value: 13.0% and 6.1%
credit:
  observed_by: TESS, Zwicky Transient Facility and ESA Gaia
  measured_by: kernl (@kernl) with OpenAI Codex
  found_by: Kostov et al. (2025) flagged both apertures. kernl (@kernl) recovered and localized the signal with OpenAI Codex.
reproduce:
  command: cd findings/code/tic-233210692-eclipse-host && uv run --no-project --isolated --with-requirements requirements.txt python -I verify.py
  files:
  - findings/code/tic-233210692-eclipse-host/REPRODUCE.md
  - findings/code/tic-233210692-eclipse-host/verify.py
  - findings/code/tic-233210692-eclipse-host/requirements.txt
  data_inputs: MAST TESScut and IRSA ZTF public light curves and ESA Gaia DR4
data:
  survey: TESS, ZTF and Gaia DR4
  release: TESS FFI sectors 15–17, 40, 47, 73, 74, 76, 84–86 and IRSA public ZTF photometry accessed 2026-12-19
  usage_rules: public, non-proprietary
known_check:
  date: '2026-12-19'
  sources:
  - ASAS-SN
  - ATLAS
  - VizieR TESS supplements
  - Zenodo sample
  - Gaia DR4 NSS and classifier
  - Kostov et al. 2025
  - VSX
  - Gaia DR3 EB
  - ZTF Chen 2020
  - TESS EB
  - Skydex
  - ExoFOP
  - arXiv
  - OpenAlex
  result: Gaia DR4 reports ECL and an SB1 orbit. Both TICs appear in the unvetted Table 2. No matching entries found in Tables 3 and 4 or the dedicated Gaia DR3 and DR4 EB tables or Villanova for the proposed host. SIMBAD queries failed and ADS full text was unavailable. Priority remains open.
reported_to: not yet
---

## Plain-language summary
Two nearby stars seemed to blink. TESS pixels place both the deep and shallow dips on the brighter star, TIC 233210692. One deep dip and one shallow dip form an eight-day cycle. Ground-based data show the deep dip at the predicted time.

## Introduction
[Kostov et al. (2025), Table 2](https://doi.org/10.3847/1538-4365/ade2d8) flagged both TIC 233210692 and TIC 233210695 without validating them. A survey of 3,652 selected stars near the north ecliptic pole independently surfaced the signal in the fainter star's aperture. This recovery tests which star varies and which period predicts the eclipses. It makes no claim to first detection.

## Methods
We extracted 1.5-pixel TESScut aperture photometry at the brighter star. Separate box searches from 0.5 to 15 days in sectors 15–17, 40 and 47, and 73, 74 and 76 found alternating minima near 4.0465 days. We doubled the interval and fitted a line to 21 primary deficit centroids with local sidebands. We reserved sectors 84–86 for testing. Sectors 14, 41 and 83 failed photometric quality checks.

We tested both eclipse phases in difference images and single-source profile fits from each position. The apertures share pixels. We checked independent ZTF data within 2.52 arcseconds using unflagged observations normalized per object ID. We approximated BTJD by adding 69.184 seconds to HJD UTC and subtracting 2457000 for phase checks only.

The standalone check uses public TESScut images and the reported clock. It compares median images within two hours of each predicted eclipse to images five to nine hours away. It measures the brightest difference pixel without fitting a stellar profile. This checks the host and the predicted eclipse phases independently of the original extraction.

## Results
Primary minima follow BTJD 1713.58796 + 8.092938 × cycle with a formal period error of 0.000002 days. Five well-sampled withheld primary times had a median absolute error of 0.38 minutes. Median central four-hour aperture losses were 13.0% across seven primaries and 6.1% across nine secondaries. Quarter-cycle controls stayed below 0.03% in absolute median depth.

The primary difference centroid in sector 85 is 1.27 arcseconds from TIC 233210692. The secondary centroid across 84–86 is 1.09 arcseconds away. From TIC 233210695 the offsets are 66.24 and 66.76 arcseconds respectively. Both fits prefer TIC 233210692. The 19 unflagged ZTF g points in the predicted primary windows have a median 11.7% loss. The secondary is less clear from the ground.

In this independent extraction the primary losses ranged from 12.43% to 12.73% and the secondary losses from 5.74% to 5.98% across the three withheld sectors. Quadrature losses stayed below 0.24% in absolute value. For all six eclipse images the peak pixel center was within 11 arcseconds of TIC 233210692 and over 58 arcseconds from TIC 233210695.

## Discussion
The verification script tests the proposed clock and location. It does not derive the period or recreate the survey, fitted centroids or figure. Its peak pixel positions are coarse at the TESS scale of about 21 arcseconds per pixel.

The deep and shallow minima repeat at different depths over multiple years. The blind box peak exceeds the inverted maximum in all groups but misses our initial signal detection efficiency threshold of six in every group. This is a targeted recovery. The timing errors are formal and the small sample cannot rule out timing variations. Only sector 85 passed the primary pixel signal threshold in the test set. Unresolved companions remain possible. Resolved eclipse photometry and double-lined spectroscopy could test for blending and constrain both masses.

[ESA Gaia DR4](https://gea.esac.esa.int/archive/) already classifies source 1634361843563128576 as ECL (classifier score 0.9594). Query gaiadr4.vari_classifier_result and gaiadr4.nss_two_body_orbit by source_id. The latter reports an SB1 orbit of 8.093312 ± 0.000467 days from 38 primary velocities, with semi-amplitude 53.14 ± 1.27 km/s. The independent photometric period agrees within 0.81 of the reported orbital standard error. We contribute the eclipse epoch, prediction check and localization of the blended signal.
