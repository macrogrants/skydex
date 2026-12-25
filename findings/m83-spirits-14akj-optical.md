---
id: m83-spirits-14akj-optical
name: M83 · SPIRITS 14akj
short_description: One of three close stars faded by 88% in Hubble images at the position of a known infrared variable.
claim: The eastern Hubble peak HSC 1304885 faded by 2.31 mag between 2004 and 2016 and is a candidate optical counterpart of SPIRITS 14akj.
claim_type: link
kind: variable-star
uat:
- Variable stars
- Light curves
- Infrared astronomy
moving: false
discoverer: Will DePue (@0hq)
discovered_date: '2026-12-24'
status: candidate
viewer: figure
images:
  figure: findings/assets/m83-spirits-14akj-optical/f02.webp
  figure_caption: The eastern peak in Hubble images fades across three visits on the same intensity scale.
  survey: auto
  fov_arcsec: 2
  cutouts:
  - src: findings/assets/m83-spirits-14akj-optical/2004.webp
    label: HST F814W · 2004-07-28 · N up, E left
  - src: findings/assets/m83-spirits-14akj-optical/2009.webp
    label: HST F814W · 2009-08-26 · N up, E left
  - src: findings/assets/m83-spirits-14akj-optical/2016.webp
    label: HST F814W · 2016-01-21 · N up, E left
coords:
  ra_deg: 204.264979
  dec_deg: -29.8492463
identifiers:
- HSC 1304885
summary_rows:
- label: F814W
  value: 23.44 → 5.92 → 2.80 µJy
- label: 2004–2016
  value: 88.0% less red light
- label: 2009–2016
  value: 0.63 mag · small aperture
- label: Webb position
  value: within 0.014″
reproduce:
  command: python3 findings/code/m83-spirits-14akj-optical/check.py
  files:
  - path: findings/code/m83-spirits-14akj-optical/report.md
    label: Full illustrated analysis, caveats and observing tests
  - path: findings/code/m83-spirits-14akj-optical/check.py
    label: Replay key numbers from the tables with Python 3
  - path: findings/code/m83-spirits-14akj-optical/offsets.csv
    label: Astrometric checks
  - path: findings/code/m83-spirits-14akj-optical/photometry.csv
    label: Hubble and ground-based photometry and controls
  - path: findings/code/m83-spirits-14akj-optical/projection.csv
    label: Webb comparison with Spitzer
  - path: findings/code/m83-spirits-14akj-optical/spitzer.csv
    label: Spitzer measurements
  - path: findings/code/m83-spirits-14akj-optical/timing.csv
    label: Paired Spitzer survey signals for the shorter cycle test
  data_inputs: MAST HST F814W j8ph0f, ib6w62 and ict401 from programs 9774, 11360 and 14059. IRSA Spitzer 2004–19, NOIRLab DECam i 2017–21 and MAST JWST F444W on 2023-03-06 at the listed coordinates.
credit:
  observed_by: HST, Spitzer/SPIRITS, DECam and JWST teams
  measured_by: Will DePue with OpenAI Codex, using public archival data
  found_by: Will DePue with OpenAI Codex (present analysis). Prior identifications credited below.
data:
  survey: HST, Spitzer/SPIRITS, DECam and JWST teams
  release: Public archive products through 24 December 2026
  usage_rules: Derived measurements and figures with archive attribution. The original data remain subject to their respective archive terms.
known_check:
  date: '2026-12-25'
  sources:
  - Hubble Source Catalog
  - SPIRITS
  - Bond et al. (2022), §8.2, Fig. 15
  - NED
  - AAVSO VSX
  - ALeRCE/ZTF
  - Skydex
  result: SPIRITS 14akj is a published variable. We suggest a specific optical association and document a longer decline. The infrared blend remains ambiguous. NED places SPIRITS 14akj about 0.1″ away. The Skydex proximity flags refer to two unrelated moving objects more than 38 arcminutes away. The automated SIMBAD and Gaia DR3 lookups were unavailable. The catalog checks are incomplete.
reported_to: not yet
---

## Plain-language summary

Three bright peaks sit close together in Hubble images of the spiral galaxy M83. The eastern one lost 88% of its red light and lines up with a very red source in Webb images.

## Introduction

[Bond et al. (2022), section 8.2](https://arxiv.org/pdf/2202.11040#page=25) reported no significant change among three bright stars in their 2009 and 2016 comparison for SPIRITS 14akj. The earlier 2004 observation changes the picture.

## Methods

We matched the published chart to the surrounding Hubble field with the center masked. All fluxes come from the science images. We measured the eastern peak in three epochs and tested for a return by adding artificial stars to ground-based images.

## Results

Fitted F814W flux densities were 23.44, 5.92 and 2.80 µJy in 2004, 2009 and 2016. Most of the change came before 2009. Even within 2009–16 a separate small aperture retained 55.7% of its earlier flux after correction against 18 controls. The published aperture choices are unknown.

Nine DECam dates in 2017–21 show no sampled return to the 2004 brightness. Webb's 2023 peak at 4.44 µm falls within 0.014″ of the early optical peak after local alignment.

A search for shorter cycles in the blended Spitzer light gave a best fit near 173 days. Fitting only the early dates favored 159 days and predicted later observations less accurately than the early average. The infrared light could still vary irregularly.

## Discussion

A northern neighbor fits the pooled infrared change almost as well and fits two dates better. A second resolved Webb image at 4.44 µm and a new red optical exposure could distinguish the two candidates. The data allow a return during gaps of up to 431 days.

[Full analysis and figures](https://github.com/macrogrants/skydex/blob/main/findings/code/m83-spirits-14akj-optical/report.md) · [Tables and numerical checks](https://github.com/macrogrants/skydex/tree/main/findings/code/m83-spirits-14akj-optical) · [Survey and related cases](https://skydex.org/hst-f814w-faders-infrared-219)
