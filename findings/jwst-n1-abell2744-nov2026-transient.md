---
id: jwst-n1-abell2744-nov2026-transient
name: "JWST-A2744-N1 (Nov 2026 Point-Source Transient)"
short_description: "New 26.3 AB JWST point source in GO 10790 (16/16 frames, 2 visits), absent in 2023/2024"
claim: "Candidate new point-source transient (RA 00:14:27.602, Dec -30:29:57.90 J2000, ±0.03\" per axis) in public JWST/NIRCam GO 10790 images on 7 and 13 Nov 2026 (16/16 exposures, S/N 6–21, fading 11% from F200W 26.27 to 26.40 AB over 6.85 d), absent in GO 2561 images of Jul 2023 and Jul 2024 (>29.1 AB in F200W)."
claim_type: new discovery
kind: transient-supernova-candidate
uat:
  - "Supernovae"
  - "Transient sources"
  - "Active galactic nuclei"
  - "James Webb Space Telescope"
moving: false
discoverer: "Piousvir Singh (@Pious1020)"
discovered_date: "2026-11-07"
viewer: figure
images:
  figure: findings/assets/jwst-n1-abell2744-nov2026-transient/n1.webp
  figure_caption: "JWST/NIRCam cutouts (1\" bar): absent Jul 2023 & Jul 2024 (GO 2561), crisp point source 7 & 13 Nov 2026 (GO 10790)."
  crosshair: false
  scale_label: "JWST/NIRCam Abell 2744 field (GO 10790 vs GO 2561)"
coords:
  ra_deg: 3.615009
  dec_deg: -30.499415
  epoch_mjd: 61351.0306
identifiers:
  - "JWST-A2744-N1"
  - "GO 10790"
summary_rows:
  - label: position (J2000)
    value: "00:14:27.602 −30:29:57.90"
    dim: "±0.03\" per axis"
  - label: 2026-11-07 00:44 UT
    value: "F200W 26.27 · F444W 26.8 AB"
    dim: "±0.05 / ±0.1 (112±5 / 71±7 nJy)"
  - label: 2026-11-13 21:02 UT
    value: "F200W 26.40 · F356W 26.55 AB"
    dim: "±0.05 / ±0.06 (100±5 / 87±5 nJy)"
  - label: last non-detection
    value: "F200W > 29.1 · F444W > 28.8"
    dim: "5σ AB, 2024-07-31 (10,050 s)"
  - label: motion (6.85 d)
    value: "< 13 mas (3σ)"
    dim: "E −1.9±3.6, N −0.1±2.7 mas"
  - label: exposures
    value: "16 / 16 frames (S/N 6–21)"
    dim: "NRCB2, NRCB4, NRCBLONG"
reproduce:
  command: "python3 findings/code/jwst-n1-abell2744-nov2026-transient/reproduce.py"
  files:
    - path: findings/code/jwst-n1-abell2744-nov2026-transient/reproduce.py
      label: "Pure-stdlib verification of all 16 single-exposure measurements and visit averages"
    - path: findings/code/jwst-n1-abell2744-nov2026-transient/exposures.csv
      label: "Calibrated single-exposure photometry, FWHMs, detector positions, and DQ flags"
  repo: "https://github.com/Pious1020/jwst-n1-abell2744-transient"
  data_inputs: "Public MAST JWST/NIRCam GO 10790 (LAPIS, PI Tacchella; 7 & 13 Nov 2026) and GO 2561 (UNCOVER; 31 Jul 2023 & 31 Jul 2024)."
credit:
  observed_by: "NASA/ESA/CSA JWST/NIRCam — GO 10790 (LAPIS, PI Tacchella) and GO 2561 (UNCOVER)"
  measured_by: "Piousvir Singh (@Pious1020), with two independent AI-assisted reductions (Claude, Anthropic; Gemini, Google Antigravity)"
  found_by: "Piousvir Singh (@Pious1020), with AI assistance"
data:
  survey: "JWST/NIRCam"
  release: "Public MAST archival exposures (GO 10790, GO 2561)"
  usage_rules: "Public non-embargoed JWST data; derived exposure CSV, scripts, and compressed cutout only."
known_check:
  date: "2026-12-24"
  sources:
    - "Live TNS (wis-tns.org, 3.615009 -30.499415, r=5\", all time): No results found (controls AT 2022zyh & SN 2025ogs recovered)"
    - "NASA ADS full text (API, 24 Dec 2026): 0 hits for GO 10790/LAPIS + Abell 2744"
    - "Skydex llms.txt (2,382 entries) & rubin.community (24 Dec 2026): 0 hits"
    - "arXiv, Zenodo, OpenAlex, GitHub, VSX (22 Dec 2026): 0 hits; newer than PLATE I (arXiv:2608.20781) and DeCoursey+ 2025 (TNS AstroNote 217)"
    - "SIMBAD: NOT checked — CDS outage active and CfA mirror timed out on 24 Dec 2026"
  result: "No prior report found as of 24 December 2026."
reported_to: "not yet (TNS submission pending account approval; repo: github.com/Pious1020/jwst-n1-abell2744-transient)"
---

## Plain-language summary
Comparing newly released James Webb Space Telescope (JWST) images of the Abell 2744 field from November 2026 against deep images from 2023 and 2024 reveals a bright new point of light (`26.3 AB` at 2 μm) sitting on a faint background galaxy. It shows up in all 16 exposures across two visits six days apart, fades by about 11%, and barely moves—consistent with a distant supernova or a flaring galactic nucleus.

## Introduction
Public JWST/NIRCam parallel observations from programme GO 10790 (LAPIS, PI Tacchella) revisit the Abell 2744 field previously mapped by GO 2561 (UNCOVER) in July 2023 and July 2024, creating a ~2.3-year baseline sensitive to high-redshift supernovae and faint transients. Searching the newly released unmosaiced November 2026 exposures avoids pipeline-registration offsets and identifies **N1** (`JWST-A2744-N1`), newer than the 2022–2025 PLATE I search (`arXiv:2608.20781`) and DeCoursey et al. (2025, TNS AstroNote 217).

## Methods
Single calibrated GO 10790 exposures (7 and 13 November 2026; `F200W`, `F356W`, `F444W` on `NRCB2`, `NRCB4`, `NRCBLONG`) were aligned to the August 2023 UNCOVER mosaic using 9–10 field galaxies and measured with two independent pipelines (star-profile and aperture difference photometry after subtracting July 2024 mosaics). Controls checked pixel drift across exposures (max separation `143.5 px` in `NRCB2`, `142.9 px` in `NRCB4`, `1,116.7 px` across `NRCBLONG`), point-spread widths against stacked field stars, inter-visit astrometric shift against JWST's `~0.12 AU` baseline, and prior non-detections in 2023 and 2024.

## Results
N1 is detected at `00:14:27.602, -30:29:57.90` J2000 (`±0.03"` per axis; initial seed `3.615001, -30.499414`) in **all 16/16 exposures** (S/N `5.9–21.2`), matching field-star widths (`0.065–0.073"` vs `0.073"` in `F200W`, `0.109–0.131"` vs `0.140"` in `F356W`, `0.135–0.159"` vs `0.166"` in `F444W`) with zero measurable motion (`E -1.9 ± 3.6`, `N -0.1 ± 2.7 mas`, `< 13 mas` at 3σ in `6.85 d`; even a body at `1,000 AU` shifts by up to `~24"` from JWST's motion). A faint host (`~14 nJy`, `F200W = 28.5 AB`) lies within `~0.1"`.

| Date (UT, mid) | MJD | Filter | New flux (nJy) | AB mag | Exp (s) |
|---|---|---|---:|---:|---:|
| 2024-07-31 01:20 | — | F200W | 5σ limit | > 29.1 | 10,050 |
| 2024-07-31 01:20 | — | F444W | 5σ limit | > 28.8 | 10,050 |
| 2026-11-07 00:44 | 61351.0306 | F200W | 112 ± 5 | 26.27 ± 0.05 | 1,632 |
| 2026-11-07 00:44 | 61351.0306 | F444W | 71 ± 7 | 26.8 ± 0.1 | 1,632 |
| 2026-11-13 21:02 | 61357.8766 | F200W | 100 ± 5 | 26.40 ± 0.05 | 1,632 |
| 2026-11-13 21:02 | 61357.8766 | F356W | 87 ± 5 | 26.55 ± 0.06 | 1,632 |

## Discussion
N1 is most likely an ordinary supernova (loose photometric estimate `z ~ 1–3`) or an active-nucleus flare in the faint underlying galaxy; no spectrum exists, so type and redshift are unknown. Aperture photometry reads 5–17% lower than the star-profile values above, two exposures carry a single `DO_NOT_USE` core pixel (excluded from averages), and **SIMBAD** was down on 24 Dec 2026 (live TNS, ADS full text, Skydex, and `rubin.community` all returned zero matches; LAPIS may independently analyze the same public frames). Optical/NIR spectroscopy or a follow-up JWST epoch would classify it and test for continued fading.
