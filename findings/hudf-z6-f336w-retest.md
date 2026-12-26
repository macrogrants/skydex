---
id: hudf-z6-f336w-retest
name: 'The 336 nm light reported from redshift-6 galaxies is not seen in deeper Hubble images of eight of the ten'
short_description: Ionizing light reported from very distant galaxies is not seen in deeper Hubble images at the one colour retested
claim: 'Saha et al. 2026 (arXiv:2604.13267v1) report ionizing light from the average of ten galaxies at redshift 5.9-6.0, in Hubble F336W at 28.52 ± 0.15 mag per galaxy (7.0 sigma). Newer, deeper F336W images (programme 18004) cover eight of the ten and do not show it: three reductions, one of them blind to our result, give 0.13 ± 0.13, 0.20 ± 0.17 and 0.17 ± 0.11 of the published light within 0.3 arcsec. With the published error counted, the measurements disagree by 3.7 to 4.7 sigma, or by 3.0 to 3.3 if blank places that hold a clear source are kept in the noise. The AstroSat and F275W detections were not retested with new images, and the origin of the published signal is not established.'
claim_type: null-result
kind: retest of reported ionizing light at redshift 6
hunt: high-z-lyman-continuum-leakers
uat:
- Reionization
- High-redshift galaxies
- Lyman-alpha galaxies
- Ultraviolet astronomy
moving: false
discoverer: Haden Wasserbaech (@spartanhaden)
discovered_date: '2026-12-24'
viewer: figure
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  figure: findings/assets/hudf-z6-f336w-retest/figure.webp
  figure_caption: 'Left: mean of the eight galaxies in the 2026 F336W images (first reduction, smoothed), and the same with a point source of the published brightness added. The circle has a radius of 0.3 arcsec. Right: measured light in units of the published light, for three reductions, with 1-sigma errors. The 2012 images are the ones the preprint used (F225W it did not use). The F225W row uses the AstroSat brightness as its unit.'
identifiers:
- arXiv:2604.13267
summary_rows:
- label: Share of the published F336W light found
  value: 0.13 ± 0.13, 0.20 ± 0.17, 0.17 ± 0.11
  dim: first, second, blind reduction; 8 galaxies, 0.3 arcsec
- label: Published value excluded at
  value: 4.8 to 7.4 sigma
  dim: 3.7 to 4.7 with the published error; 3.0 to 3.3 if blank places holding a source are also kept
- label: All ten galaxies
  value: 0.02 ± 0.16, 0.10 ± 0.17, 0.04 ± 0.13
  dim: two of them from the shallower 2012 images
- label: Not retested with new images
  value: AstroSat N242W (8.4 sigma), Hubble F275W (5.0)
  dim: AstroSat image not examined; F275W only in the 2012 images
reproduce:
  command: 'cd findings/code/hudf-z6-f336w-retest/ && uv run --with numpy python check_numbers.py'
  files:
  - path: findings/code/hudf-z6-f336w-retest/README.md
    label: What each file is, inputs, order of the scripts
  - path: findings/code/hudf-z6-f336w-retest/check_numbers.py
    label: Recomputes the quoted numbers
  - path: findings/code/hudf-z6-f336w-retest/fluxes.csv
    label: Light at every galaxy, all images and reductions
  - path: findings/code/hudf-z6-f336w-retest/noise.csv
    label: Noise and return of planted sources
  - path: findings/code/hudf-z6-f336w-retest/blanks.csv
    label: 4,000 blank places per reduction
  - path: findings/code/hudf-z6-f336w-retest/refill_settings.csv
    label: Mask-and-refill imitation, all settings tried
  - path: findings/code/hudf-z6-f336w-retest/other_tests.csv
    label: Further checks (fourth reduction, centres, coverage, halves, detector losses, known sources)
  - path: findings/code/hudf-z6-f336w-retest/PLAN.md
    label: Rules fixed before measuring, and the outcome
  - path: findings/code/hudf-z6-f336w-retest/make_figure.py
    label: Draws the figure (scripts of the reductions are in the folders first, second, blind and fourth)
  repo: null
  data_inputs: 'Public Hubble files at MAST: 64 F336W exposures of programme 18004 (11 GB) and the UVUDF version 2.0 mosaics. Not attached.'
credit:
  observed_by: 'NASA/ESA Hubble Space Telescope, programmes 18004 (HyperDeepUV, PI M. Hayes) and 12534 (UVUDF, PI H. Teplitz)'
  measured_by: Haden Wasserbaech, working with Claude AI agents
  found_by: 'Haden Wasserbaech, working with Claude AI agents. The galaxy sample and the detections tested here are from Saha et al. 2026 (arXiv:2604.13267).'
data:
  survey: Hubble WFC3/UVIS; positions from JWST (JADES) and VLT/MUSE
  release: Programme 18004 F336W exposures (2 to 11 July and 25 to 26 October 2026); UVUDF mosaics version 2.0; JADES catalogue version 2.0; MUSE Hubble Ultra Deep Field data release 2
  usage_rules: 'Public data. Based on observations made with the NASA/ESA Hubble Space Telescope, obtained from the data archive at the Space Telescope Science Institute, operated by AURA under NASA contract NAS 5-26555. HyperDeepUV: Goovaerts et al. 2026 (arXiv:2606.04136). UVUDF: Teplitz et al. 2013, Rafelski et al. 2015. JADES: Rieke et al. 2023, Eisenstein et al. 2023. MUSE: Bacon et al. 2023. Star profiles: Anderson & King 2000 (STScI library). Filter curves: SVO Filter Profile Service, Rodrigo et al. 2012, Rodrigo & Solano 2020, Rodrigo et al. 2024. Software: SExtractor (Bertin & Arnouts 1996), SEP (Barbary 2016), Astropy.'
known_check:
  date: '2026-12-26'
  sources:
  - arXiv, ADS (citations and full text), Zenodo, Crossref and a web search, 2026-12-26
  - Skydex entries (copy of 2026-12-26), pull requests, and GitHub code search, 2026-12-26
  - MAST, for newer exposures of programme 18004, 2026-12-26
  result: "No published version of the preprint, no reply to it and no other retest found. arXiv lists only version 1 (April 2026, submitted to ApJ). The one citing paper in ADS (Fontana et al. 2026, arXiv:2609.40000) mentions the detection without testing it. MAST holds no F336W exposure of programme 18004 later than the 64 considered here. Nearest work: David Jimenez Alba's Skydex entry hst-go18004-go17730-highz-lyc-leakers-audit (Zenodo 25429008), which uses the same images for reported sources at redshift 3 to 4. The authors of the preprint were not asked."
reported_to: not yet
---

## Plain-language summary
A 2026 preprint reported ionizing light, the kind that cleared the fog of the early universe, from the average of ten very distant galaxies. Deeper Hubble images of eight of them do not show it at the one wavelength they cover.

## Introduction
Saha et al. (2026) report three detections: AstroSat N242W (8.4 sigma), Hubble F275W (5.0) and Hubble F336W (7.0). The Hubble values come from public 2012 images (UVUDF). After the preprint, programme 18004 (HyperDeepUV) added 64 F336W exposures. We do not question the galaxies or their distances.

## Methods
We averaged the light at the eight galaxies covered. The error is the scatter of such averages at blank places without a clear source. Three AI-agent reductions started from the 64 single exposures and kept 52, 60 and 55 of them; the others were left out for failed guiding, or for blurred or misaligned images. The third agent knew the published brightness and the positions, but not our result. The 2026 values are relative to planted sources of the published brightness.

## Results
Share of the published F336W light within 0.3 arcsec:

| Reduction | Eight galaxies | All ten (two from 2012 images) | Published value excluded, eight | With its own error | Also keeping blank places that hold a source |
|---|---|---|---|---|---|
| First | 0.13 ± 0.13 | 0.02 ± 0.16 | 6.7 sigma | 4.6 | 3.0 |
| Second | 0.20 ± 0.17 | 0.10 ± 0.17 | 4.8 | 3.7 | 3.1 |
| Blind | 0.17 ± 0.11 | 0.04 ± 0.13 | 7.4 | 4.7 | 3.3 |

The preprint made both mean and median stacks and does not say which gives its value. The table gives means; our medians for the eight are 0.15, 0.11 and 0.17 of the published light, so the choice does not matter here.

A fourth, shorter reduction gives 0.13 ± 0.17 for seven of the eight. Light fainter than 29.2 to 29.5 mag per galaxy (2 sigma, if point-like) is not excluded.

**The preprint's own images.** In the 2012 images, plain sums show no significant light at nine of the galaxies. This is no independent evidence: the data are the same, and the published light would be only a 3.3 to 4.3 sigma signal there in F336W and 3.0 to 3.2 in F275W. The tenth, G10, lies outside these images, although the preprint counts it in both stacks; we do not know how it was handled.

**Smaller circle.** If the light is point-like, as the preprint finds, a 0.15 arcsec circle is a sharper test. With the published errors counted, it excludes the published F336W value at 6.1 to 6.3 sigma in the 2026 images. In the 2012 images it excludes F336W at 5.3 and 5.6 (two reductions) and F275W at 5.0 and 5.2.

## Ruled out

| Other explanation | Why not |
|---|---|
| 2026 images too shallow | The published light would be a 6 to 9 sigma signal |
| Different centres | We centre on JWST positions for six of the eight galaxies (for G6 and G8 see Limits), the preprint on MUSE ones. At the MUSE positions (public table, 0.36 arcsec steps) the second reduction gives 0.06 ± 0.17. The brightest spots within 0.3 arcsec are no brighter than at blank places |
| Light lost in the ageing detector | Near 29 mag we measure losses of 11 to 18% (each ± 5%). With 18% and Galactic dust, 3.6 to 5.6 sigma remain (3.0 to 4.0 with the published error) |

## Limits
- **Cause unknown.** In our imitation, masking and refilling the surroundings, as the preprint does, gives blank places a false central signal of 2.6 to 4.2 sigma on average for settings that mask the 8 to 15% of pixels it quotes. But those settings do not fit its own blank-sky test.
- **AstroSat.** We did not examine that image. Hubble F225W shows nothing at its seven galaxies, which argues against compact light with a smooth spectrum, but not firmly against an unusual spectrum or light spread over AstroSat's blur.
- **Weaker significance.** The table's last column keeps blank places that hold a source, if at least 0.8 arcsec from every catalogued one. Without the published error it would read 3.4, 3.7 and 4.0 (fourth reduction: 5.2, or 4.0 with that error). At 0.6 arcsec, the blind agent's rule, a few very bright objects swamp the error. Counting this noise, the published error, 18% detector loss and Galactic dust all at once leaves 2.4 to 2.7 sigma. But such objects add light and do not hide it: in all three reductions, fewer than 1 in 10,000 stacks of these blank places plus the published light come out as faint as our galaxies.
- All reductions share the same exposures. G6 and G8 have no JWST counterpart in the preprint; we found their centres by matching our stack of the 2012 images to the preprint's published picture.
