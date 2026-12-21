---
id: m31-j004638-two-dimmings
name: "Two dimmings of LGGS J004638.17+420008.9 in M31"
short_description: "An Andromeda red supergiant faded twice, with independent observations of both dips."
claim: "Archival data link two deep optical lows in a known M31 red supergiant to independent infrared fading in 2020 and a second optical detection in December 2024. The source is a follow-up candidate for episodic mass loss."
claim_type: link
kind: red-supergiant-episodic-dimming
uat: ["Red supergiant stars", "Variable stars"]
moving: false
hunt: episodic-mass-ejections-massive-stars
discoverer: "Alhwyn Geonzon (@Alhwyn) with Codex"
discovered_date: "2026-12-20"
viewer: figure
images:
  fov_arcsec: 40
  scale_label: "40″ across"
  cutout: findings/assets/m31-j004638-two-dimmings/2019.png
  cutout_label: "ZTF r · July–October 2019 · north up, east left"
  cutouts:
    - src: findings/assets/m31-j004638-two-dimmings/2019.png
      label: "ZTF r · Jul–Oct 2019 · 4 nights"
    - src: findings/assets/m31-j004638-two-dimmings/2020.png
      label: "ZTF r · Sep–Oct 2020 · 7 nights"
    - src: findings/assets/m31-j004638-two-dimmings/2021.png
      label: "ZTF r · Sep–Nov 2021 · 4 nights"
    - src: findings/assets/m31-j004638-two-dimmings/2024.png
      label: "ZTF r · Dec 2024 · 7 nights"
    - src: findings/assets/m31-j004638-two-dimmings/2026.png
      label: "ZTF r · May 2026 · 4 nights"
  figure: findings/assets/m31-j004638-two-dimmings/lightcurve.png
  figure_caption: "ZTF r nightly medians, 2018–2025. Orange marks the 30-day window around 8 October 2020 and the December 2024 observations. The sky images include later public exposures and use a fixed brightness scale."
coords:
  ra_deg: 11.659068969
  dec_deg: 42.002429195
identifiers: ["LGGS J004638.17+420008.9", "Gaia DR3 375294074822959488", "2MASS J00463817+4200087", "ZTF 695211100059904", "VSX 2623597"]
summary_rows:
  - label: "2020 ZTF r"
    value: "0.99 mag fainter"
    dim: "vs 643-night median"
  - label: "2024 LCO r′"
    value: "0.82 mag fainter"
    dim: "vs Dec 2025"
  - label: "Cause"
    value: "Unresolved"
credit:
  observed_by: "ZTF at Palomar, NEOWISE, Las Cumbres Observatory and SPHEREx"
  measured_by: "Alhwyn Geonzon (@Alhwyn) with Codex"
  found_by: "Alhwyn Geonzon (@Alhwyn) with Codex, archival comparison"
data:
  survey: "ZTF, NEOWISE-R, LCO, SPHEREx"
  release: "ZTF public r light curve and science frames, NEOWISE-R single exposures, LCO public reduced images, SPHEREx DR1 and QR3"
  usage_rules: "Original plots and registered ZTF stacks based on public data from IRSA. This work makes use of observations from the Las Cumbres Observatory global telescope network. LCO images are not redistributed."
known_check:
  date: "2026-12-21"
  sources: ["Skydex findings and pull requests", "VizieR", "AAVSO VSX", "Gaia DR3", "Gordon et al. 2016", "Soraisam et al. 2018", "Ren et al. 2019"]
  result: "Known dusty variable. No separate Skydex report identified for these dips under the checked identifiers. No priority claim."
reported_to: "not yet"
---

## Plain-language summary

A red supergiant in Andromeda faded in 2020 and again in late 2024. Infrared observations caught the first fade, and a second optical telescope caught the next one while monitoring a nearby nova.

## Introduction

[Gordon et al.](https://doi.org/10.3847/0004-637X/825/1/50) reported dust around this [known variable](https://www.aavso.org/vsx/index.php?view=detail.top&oid=2623597). [Soraisam et al.](https://arxiv.org/abs/1803.09934) reported a 301-day period. The question is whether the two deep lows can be distinguished from ordinary variability and blending with nearby cluster AP 129.

## Methods

We screened 237 M31 stars and examined 643 nightly medians for [ZTF](https://irsa.ipac.caltech.edu/Missions/ztf.html) r object 695211100059904. We compared 2020 [NEOWISE](https://irsa.ipac.caltech.edu/Missions/wise.html) W1 visits against the same seasons in 2019 and 2021, correcting for nearby stars. In [Las Cumbres images](https://archive-api.lco.global/frames/?covers=POINT%2811.659068969%2042.002429195%29&start=2024-11-01&end=2025-02-01&RLEVEL=91&limit=100), we fitted the star and cluster separately, calibrated against Pan-STARRS and tested the position of the change with a separate image subtraction.

## Results

Eleven ZTF nights in a 30-day window centered on 8 October 2020 gave median r = 19.68, or 0.99 mag fainter than the overall median. W1 faded by 0.38 and 0.35 mag in July and December. Five nights in early December 2024 averaged 53% less red flux than three nights in early December 2025 at Las Cumbres, a difference of 0.82 mag (night-resampling range 0.71–0.93 mag, middle 95%, excluding systematics).

Against December 2023, ZTF and Las Cumbres measured declines of 1.29 and 1.21 mag respectively, with only one Las Cumbres reference night. Subtracting ten December 2024 exposures from a matched [3 December 2025 reference](https://archive-api.lco.global/frames/89476195/) placed the deficit 0.19″ from the star and 2.07″ from AP 129.

## Discussion

These observations support two low states at the star. The selection was retrospective, the events use different brightness baselines, and irregular variability or unresolved blends remain possible. [SPHEREx](https://irsa.ipac.caltech.edu/onlinehelp/spherex/spherex/sp.html) observations began about seven months after the estimated second minimum and showed no clear subsequent increase in warm excess. Neither new dust nor a surface mass ejection is established. Spectra before and during another decline could test for outward-moving gas while tracking temperature changes.
