---
id: at2021abae
name: AT2021abae
short_description: Candidate supernova, off-centre in its galaxy, whose surrounding dust glowed brightly in the infrared
subtitle: M_r -19.2 · W1 +30% at +389 d (obs) · T_dust ≈ 900–1700 K · 2.3 ± 0.6 kpc off-nucleus · no public spectrum
claim: 'AT2021abae, a ZTF transient without a public spectrum or classification, is a candidate interacting supernova 2.3
  ± 0.6 kpc from the centre of a star-forming galaxy. New here (no prior report found): its host brightened by 30% in the
  mid-infrared by +389 d (obs) as nearby dust was heated to 900–1700 K; its dust reaches 0.46–0.68× the peak dust luminosity
  of SN 2010jl (ours at +359 d rest, SN 2010jl at 465 d). Undecided: what heats that dust, because the late optical light is not measured.'
claim_type: new discovery
status: candidate
kind: supernova-candidate
uat:
- Type II supernovae
- Circumstellar dust
- Infrared excess
- Transient sources
moving: false
discoverer: Andrew Montague (@montnyc)
discovered_date: '2026-12-17'
viewer: data-plot
coords:
  ra_deg: 166.31848
  dec_deg: 32.62331
  epoch_mjd: 59521.48
identifiers:
- AT2021abae
- ZTF21achaksc
- ATLAS21bmhe
- Gaia21evo
host:
  name: SDSS J110516.51+323725.0
  aliases:
  - WISEA J110516.50+323725.1
  z: 0.08225
  class: star-forming (BPT; WHAN marginal)
images:
  crosshair: false
  cutouts:
  - src: findings/assets/at2021abae/cutout.webp
    label: Legacy Surveys DR10 grz (asinh) · transient (red), host nucleus (cyan)
  - src: findings/assets/at2021abae/neowise_w1_diff.webp
    label: NEOWISE W1 before / after / difference · forced photometry at the transient position S/N 14.2
  - src: findings/assets/at2021abae/wise_lightcurve.webp
    label: NEOWISE W1/W2 change vs 30 control galaxies
  - src: findings/assets/at2021abae/ztf_colour.webp
    label: ZTF light curve, g−r colour and blackbody temperature (rest frame)
  cutout_label: Legacy DR10 grz cutout; NEOWISE stacks; light curves
  fov_arcsec: 25.6
  scale_label: 5" = 8.0 kpc
summary_rows:
- label: class
  value: candidate interacting SN (IIn-like)
  dim: 'photometric only · Superphot+ p(IIn) 0.823 (IIn purity 0.51) · ALeRCE LC: SLSN 0.47 / SNII 0.39; stamp: SN 0.80 ·
    Ia-CSM not excluded'
- label: peak
  value: M_r -19.24
  dim: z 0.08225 · discovered by ZTF, reported to TNS by ALeRCE
- label: offset
  value: 1.46" = 2.3 ± 0.6 kpc
  dim: 3.8σ with the g−r position difference as systematic
- label: W1 excess
  value: +29.7%
  dim: z_scat 12.2 at +389 d (obs) · 0/30 controls as high
- label: W2 excess
  value: +41.9%
  dim: z_scat 7.7 · best control z_scat 6.7
- label: dust
  value: T ≈ 900–1700 K
  dim: β = 2 to blackbody · L ≈ 2.8e42–4.1e42 erg/s at +359 d (rest)
- label: dust L rank
  value: rank 1–3 (5–7 with excluded entries)
  dim: up to 55 ranked (54 published objects plus ours), over H0, dust-model, subset (all, mid-IR fits) and epoch-matched
    variants; up to 61 with the excluded entries added back · margins < 2×
- label: E_IR
  value: ≥ 8.8e49 erg
  dim: minimum over three dust models at p16, +359 to +842 d (rest)
- label: SPHEREx (tentative)
  value: 4.1–5.0 µm +22 ± 6%
  dim: +1282 to +1645 d (obs) · 3.7σ vs controls · empirical p ≈ 0.03, the floor for 30 controls · pre-registered aperture
    1.7σ · secondary (ePSF) method
- label: prior reports
  value: No prior report found
  dim: see the list of sources not checked below
viewer_data:
  export_pill: M_r -19.2 · W1 +30% · T_dust ≈ 900–1700 K
  plot:
    mode: timeseries
    x_label: observed days from ZTF r-band peak
    y_label: 'flux density (µJy): ZTF difference flux; NEOWISE excess over the pre-peak baseline'
    y_suffix: ' µJy'
    series:
    - label: ZTF g
      color: '#16a34a'
      style: points
      points: [[-12.0, 114.3, 13.6], [-9.0, 102.3, 16.0], [0.0, 95.9, 8.3], [2.1, 103.8, 6.6], [4.0, 93.7, 7.2], [6.0, 93.6, 7.3], [11.0, 96.2, 7.0], [29.0, 84.0, 7.8], [101.8, 45.8, 9.0], [103.8, 63.5, 16.3], [106.7, 65.5, 16.4], [114.8, 55.5, 5.7], [116.9, 54.5, 7.5], [149.9, 45.8, 5.5], [152.9, 48.1, 5.5], [154.9, 45.8, 7.0], [156.8, 47.0, 6.7], [160.7, 57.7, 14.0], [165.8, 50.2, 10.3], [167.8, 47.4, 9.4], [171.8, 43.8, 5.7], [175.7, 41.2, 5.0], [177.7, 46.5, 6.5], [179.8, 43.5, 7.4], [181.8, 45.5, 7.1], [195.7, 43.8, 6.1], [201.8, 37.6, 6.2], [203.8, 42.0, 6.9], [209.7, 44.8, 6.4], [216.7, 54.8, 13.9]]
    - label: ZTF r
      color: '#dc2626'
      style: points
      points: [[-24.0, 100.4, 11.9], [-24.0, 96.2, 9.8], [-24.0, 78.3, 11.4], [-24.0, 74.1, 10.0], [-24.0, 78.4, 11.0], [-23.0, 76.4, 17.3], [-23.0, 81.6, 16.6], [-23.0, 82.5, 12.7], [-23.0, 70.5, 11.3], [-23.0, 76.8, 10.6], [-12.0, 119.6, 11.6], [-9.0, 121.2, 9.3], [0.0, 130.6, 8.4], [2.0, 115.2, 6.7], [4.0, 118.4, 6.2], [9.0, 107.4, 11.9], [11.0, 124.2, 6.5], [17.0, 125.6, 11.0], [29.0, 97.0, 7.3], [101.9, 78.0, 8.9], [103.8, 88.1, 10.4], [106.9, 90.4, 12.6], [114.9, 85.6, 5.3], [116.9, 65.0, 8.9], [119.8, 77.2, 8.0], [149.9, 68.1, 4.3], [152.8, 69.9, 6.3], [154.9, 81.3, 11.7], [160.8, 61.7, 8.7], [162.8, 73.0, 11.2], [165.9, 80.1, 11.2], [167.8, 78.2, 9.9], [173.7, 67.9, 17.9], [175.7, 68.9, 5.0], [177.8, 76.5, 5.9], [179.7, 71.5, 6.0], [181.8, 78.0, 8.3], [186.7, 77.5, 11.4], [186.8, 73.2, 6.5], [188.7, 79.1, 10.4], [190.8, 74.2, 11.5], [192.7, 67.7, 8.9], [197.7, 73.7, 5.8], [197.7, 67.9, 4.5], [201.7, 69.3, 7.5], [203.7, 68.8, 6.2], [205.7, 70.3, 12.9], [209.8, 79.9, 10.2], [211.7, 66.1, 5.9], [214.7, 66.6, 5.8], [216.8, 67.6, 12.4], [330.0, 45.5, 10.3], [331.0, 39.5, 7.8], [331.0, 51.0, 12.8], [331.1, 50.6, 9.5], [332.1, 46.6, 13.9], [338.0, 38.8, 6.5], [338.0, 46.1, 8.1], [338.0, 39.5, 8.1], [338.0, 43.3, 9.7], [352.0, 44.6, 6.3], [380.1, 30.8, 5.6]]
    - label: NEOWISE W1 excess
      color: '#7c3aed'
      style: points
      points: [[-2721.7, 9.9, 12.6], [-2531.3, 11.0, 17.8], [-2362.7, 4.2, 12.3], [-2169.3, 9.7, 10.7], [-2003.9, -2.6, 12.5], [-1802.3, 6.3, 9.6], [-1640.5, -3.1, 18.3], [-1438.1, -33.2, 9.1], [-1280.0, -9.3, 20.9], [-1073.9, -4.4, 15.9], [-915.7, 10.5, 10.2], [-706.9, 0.0, 20.1], [-551.3, 24.4, 11.8], [-342.5, -3.1, 9.5], [-184.6, -17.3, 9.3], [21.5, 44.2, 10.1], [179.7, 42.5, 12.0], [388.6, 166.9, 14.0], [546.8, 137.3, 11.4], [752.8, 148.0, 13.6], [911.0, 125.8, 11.2]]
    - label: NEOWISE W2 excess
      color: '#0ea5e9'
      style: points
      points: [[-2721.7, -15.3, 22.9], [-2531.3, 31.6, 22.0], [-2362.7, -0.7, 20.3], [-2169.3, -11.1, 11.3], [-2003.9, -7.6, 25.2], [-1802.3, 0.0, 27.6], [-1640.5, -31.4, 11.3], [-1438.1, 32.5, 27.5], [-1280.0, 24.2, 18.6], [-1073.9, -37.1, 18.4], [-915.7, 7.0, 30.5], [-706.8, 11.9, 13.1], [-551.3, 13.2, 17.4], [-342.5, 0.5, 17.7], [-184.6, -32.0, 15.2], [21.5, 74.6, 18.3], [179.7, 14.5, 25.1], [388.6, 146.6, 22.5], [546.8, 150.8, 14.0], [752.9, 132.8, 30.3], [911.0, 111.9, 11.4]]
reproduce:
  command: uv run --no-project --with requests --with pandas --with numpy --with scipy --with astropy --with matplotlib --with
    pillow python -I findings/code/at2021abae/reproduce.py --images --validate --assets findings/assets/at2021abae
  files:
  - path: findings/code/at2021abae/README.md
    label: Detailed tables behind this page, and the follow-on commands
  - path: findings/code/at2021abae/reproduce.py
    label: Live end-to-end analysis, echo tests, ZTF data-release late light, validation, figures
  - path: findings/code/at2021abae/results.json
    label: Every number in this page (with gate0.json and spherex.json)
  - path: findings/code/at2021abae/spherex.py
    label: TENTATIVE SPHEREx late-time check (reproducible from its own cache)
  - path: findings/code/at2021abae/spherex.json
    label: SPHEREx results
  - path: findings/code/at2021abae/gate0.py
    label: Prior-report queries with positive controls
  - path: findings/code/at2021abae/gate0.json
    label: Prior-report results
  - path: findings/code/at2021abae/make_finding.py
    label: Renders this page; every number and yes/no word is read from the JSON
  - path: findings/code/at2021abae/page_template.txt
    label: This page with every number as a placeholder
  - path: findings/code/at2021abae/readme_template.txt
    label: README with placeholders
  - path: findings/code/at2021abae/numbers_map.json
    label: Placeholder -> JSON path, rounding, display
  - path: findings/code/at2021abae/check_numbers.py
    label: Re-runs make_finding and diffs every output; recomputes derived values and flags from raw inputs
  - path: findings/code/at2021abae/tamper_tests.py
    label: Plain and coordinated tamper tests that must all fail
  - path: findings/code/at2021abae/FREEZE.txt
    label: SHA-256 of the code and cuts, with dated amendments (post hoc)
  - path: findings/code/at2021abae/sn_ir_luminosity_table.csv
    label: Compilation of published SN dust luminosities (paper and table per row)
  data_inputs: ALeRCE ZTF API; ZTF public data-release light curves (IRSA); SDSS SkyServer DR18; de Soto et al. 2024, ApJ 974, 169 (Superphot+), Zenodo record 12519870; IRSA TAP (NEOWISE-R,
    AllWISE, SPHEREx obscore), IRSA IBE NEOWISE-R L1b frames, IRSA SPHEREx level-2 byte-range reads, IRSA DUST; NOIRLab Data
    Lab; SVO filter profiles; eROSITA-DE upper limits; VizieR mirrors; Legacy Survey viewer
credit:
  observed_by: ZTF (Palomar Oschin Schmidt telescope; discovery and TNS report via ALeRCE); NEOWISE-R and AllWISE; SPHEREx;
    SDSS; DESI Legacy Imaging Surveys DR10; eROSITA-DE
  measured_by: Andrew Montague (@montnyc)
  found_by: ZTF/ALeRCE (transient discovery); Andrew Montague (@montnyc) (mid-IR dust excess and classification analysis)
data:
  survey: ZTF, NEOWISE-R, SPHEREx, SDSS, Legacy Surveys DR10
  release: ALeRCE alerts; ZTF public data release; NEOWISE-R single exposures; SPHEREx level-2; SDSS DR18; Legacy Surveys
    DR10
  usage_rules: Public archive data; figures are derived from public images and catalogs.
known_check:
  date: '2026-12-18'
  sources:
  - SIMBAD
  - NED names
  - TNS
  - arXiv
  - OpenAlex
  - Zenodo
  - Skydex main
  - Skydex open PRs
  - ADS full text (manual web UI)
  - VizieR AAVSO VSX, GCVS, ASAS-SN variable stars, Gaia DR3 variability
  - Szalai et al. 2019 Spitzer SNe
  - Jiang et al. 2021, ApJS 252, 32
  result: No prior report found; see the page for sources not checked
reported_to: not yet
---

## Plain-language summary

A candidate supernova exploded 387 megaparsecs away, off to one side of a star-forming galaxy, and was seen fading for about 351 days. Months later the same spot glowed in the infrared as dust there was heated to about 900–1700 K. The long-lasting light and the dust point to an explosion running into gas the star shed earlier; no public spectrum confirms the type.

## Introduction

Interacting supernovae run into gas their progenitors shed before exploding, and some heat or form dust that glows in the mid-infrared for years, as SN 2010jl did. Such dust glows are measured for few supernovae, mostly with Spitzer.

## Methods

ZTF found AT2021abae on 2021-10-10 (92 of 96 alert detections, after removing duplicates) and ALeRCE reported it to TNS; it was never classified. NEOWISE visits are compared with the pre-peak median and with 30 control galaxies. After removing the supernova's blackbody, the excess is fitted with blackbody, β = 1 and β = 2 dust.

## Results

| Quantity | Value |
| --- | --- |
| Offset | 1.46 ± 0.38" = 2.3 ± 0.6 kpc (3.8σ) |
| Peak | M_r -19.24, M_g -19.10 |
| Colour | g−r 0.05 at the g peak (9500 K), reddening +0.18 ± 0.05 mag per 100 d (rest) |
| W1 / W2 excess | +29.7% (z_scat 12.2) / +41.9% (z_scat 7.7; best control 6.7); still present at the last NEOWISE visit (+911 d, obs; z_scat 9.2) |
| Dust at peak L | blackbody 1700 K (1200–2200), 4.1e42 erg/s; β = 1 1100 K (900–1400), 3.2e42 erg/s; β = 2 900 K (700–1000), 2.8e42 erg/s at +359 d (rest) |
| E_IR | ≥ 8.8e49 erg (p16 minimum over three models; blackbody 1.4e50) |
| vs SN 2010jl | 0.68× (blackbody) to 0.46× (β = 2) at 465 d (2040 K), not all within 2×; ours at +359 d (rest) |

**Timeline.** A marginal early W2 excess at +22 d (obs; z_scat 3.25 vs a null of 1.90; 1 of 30 controls as high); W1 then rose between +180 and +389 d (obs).

**Mechanism (undecided).** An echo of the optical peak at its measured colour is excluded for blackbody and β = 1 grains. L_dust/L_opt is 0.57–1.16 if L_opt stayed at its last alert value; it is 3–7× (≥ 2.8× at p16) if the optical kept fading, which needs shock or X-ray heating, unseen UV or an echo by β = 2 grains. ZTF data-release photometry measures the host nucleus 1.3–1.4″ away and fails its method check (rms pull 3.2 / 4.2 in g / r; limit 2), so it does not constrain the late light.

**SPHEREx (tentative).** At +1282 to +1645 d (obs), ePSF photometry puts the host 21.7 ± 5.8% above its pre-explosion W2 level at 4.1–5.0 µm, above all 30 controls (3.7σ; empirical p ≈ 0.03, the floor for 30 controls). ePSF was chosen after seeing the aperture scatter; the pre-registered aperture test gives +23 ± 13% (1.7σ). If confirmed, it would extend the NEOWISE excess.

## Tests that could have killed it

| Test | Result |
| --- | --- |
| Catalog artefact | W1 peak z_scat 12.2–18.0 vs leave-one-out nulls 3.38–4.07 |
| Pixels | difference image S/N 14.2 at the transient position |
| Survey drift | 0 of 30 controls reach the W1 excess |
| On the nucleus | light centroid moves 0.31 ± 0.05" toward the transient (0.30" predicted); difference-image centroid χ² 5.3 (transient) vs 38.5 (nucleus) |
| Validation battery | known positive SN 2018crl PASS; 4 of 30 controls also pass (13%): non-discriminating, not relied on |
| Injection-recovery | NOT TESTED |

## Alternatives considered

AGN flare: star-forming host, narrow lines, X-ray/radio limits, off-nuclear (a weak AGN is not excluded). Tidal disruption: off-nuclear, 9500 K at the earliest colour, cooling. SLSN: ALeRCE's light-curve classifier ranks SLSN first (0.47), but M_g -19.10 is 0.7 mag fainter than the M_g -19.8 lower edge of SLSNe-I and 2.0 mag fainter than the PTF mean (Gal-Yam 2019, ARA&A 57, 305). SN Ia-CSM: not excluded (Superphot+ has no such class; README).

## Prior reports

No prior report found (2026-12-18). Searched with a passing positive control: SIMBAD; NED names; TNS; arXiv; OpenAlex; Zenodo; Skydex main; Skydex open PRs; ADS full text (manual web UI); VizieR AAVSO VSX, GCVS, ASAS-SN variable stars, Gaia DR3 variability; Szalai et al. 2019 Spitzer SNe; Jiang et al. 2021, ApJS 252, 32. Not searched, or no control:

- could not check: WISE Transient Pipeline (WTP) IR TDEs; BTS SNe Ia-CSM with NEOWISE; Sun et al. 2022 mid-IR SLSNe; Gaia alerts light curve
- not in VizieR: Fox et al. 2011, ApJ 741, 7; Fox et al. 2013, AJ 146, 2; Tinyanont et al. 2016 SPIRITS SNe
- could not check (mirrors failed the all-catalog query): VizieR all-catalog cone
- replaced by mirrors: CDS Strasbourg native services
- not applicable (TESS exoplanet candidates): ExoFOP
- searched, no control: GitHub code search (gh CLI, authenticated, by the author)

## Discussion and follow-up

A spectrum would settle the class. ZTF forced photometry (it needs an account) would settle the late optical light. Caveats: late alert photometry is biased bright; WISE colour corrections are not applied; cooler dust is missed.

## Reproduce

```bash
python -I findings/code/at2021abae/reproduce.py --images --validate --assets findings/assets/at2021abae
```

Dependencies: this page's reproduce field. Follow-on commands: README.md.
