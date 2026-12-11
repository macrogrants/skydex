---
id: wise-warm-dust-sun-like-stars
name: WISEA J052821.18+781027.1
batch_count: 4
short_description: "Four G dwarfs, two +7 Gyr, up to 196× brighter at 22 µm"
claim: "Four solar-type dwarfs, WISEA J052821.18+781027.1, WISEA J062318.92+005347.2, WISEA J165502.73-594903.3 and WISEA J222151.99-090934.6, are 7 to 29 times brighter than their photospheres at 12 µm and 31 to 196 times at 22 µm, with the 12 µm light within 0.27″ of each star on unWISE. I attribute the excess to warm dust at 230–300 K, 2 × 10³ to 6 × 10⁵ times more than a belt in collisional steady state could hold at each star's age."
claim_type: new discovery
kind: infrared-excess
moving: false
discoverer: "Adam Betka (@adambetka2)"
discovered_date: "2026-10-27"
viewer: figure
images:
  cutout: findings/assets/wise-warm-dust-sun-like-stars/cutouts.webp
  cutout_label: "Pan-STARRS1 gri, J1655-5949 SkyMapper DR4 gri · 3′ fields · N up, E left"
  crosshair: false
  figure: findings/assets/wise-warm-dust-sun-like-stars/figure.webp
  figure_caption: "Top: each star at WISE 3.4 µm (starlight) and 22 µm (excess), 3′ fields, N up, E left; ticks mark the star. Field stars fade at 22 µm and all four stars stay bright. Bottom: measured flux over the photosphere at 2MASS J and H and WISE 3.4–22 µm, with the photosphere plus one blackbody per star (237, 241, 302 and 232 K). J0528+7810: white circles, solid line. J0623+0053: open squares, dashed line. J1655-5949: grey triangles, dotted line. J2221-0909: open diamonds, dash-dot line."
coords:
  ra_deg: 82.088159
  dec_deg: 78.174199
identifiers:
  - WISEA J052821.18+781027.1
  - Gaia DR3 552588812974325120
  - TIC 142151998
  - 2MASS J05282120+7810270
  - WISEA J062318.92+005347.2
  - Gaia DR3 3123364302861180032
  - TIC 293853470
  - 2MASS J06231893+0053472
  - WISEA J165502.73-594903.3
  - Gaia DR3 5914805003276584832
  - TIC 344673494
  - 2MASS J16550274-5949030
  - WISEA J222151.99-090934.6
  - Gaia DR3 2615318634369233024
  - TIC 39907110
  - 2MASS J22215199-0909344
summary_rows:
  - label: 22 µm excess
    value: "31× to 196×"
    dim: "four G dwarfs, Teff 5300–5800 K"
  - label: 12 µm centroid
    value: "0.08″ to 0.27″ from the star"
    dim: "unWISE · TYC 1962-296-1 blend at 1.38″"
  - label: dust
    value: "232 to 302 K"
    dim: "1.4% to 7.3% of the star's luminosity"
  - label: dust over steady state
    value: "2 × 10³ to 6 × 10⁵ times"
    dim: "Wyatt et al. 2007 limit, at each star's youngest allowed age"
  - label: chance alignment
    value: "≤ 9.1 × 10⁻⁷ per star"
    dim: "1.4 × 10⁻⁶ for all four"
reproduce:
  command: "cd findings/code/wise-warm-dust-sun-like-stars && python3 excess.py run && python3 localise.py run && python3 unwise_localise.py run && python3 chance.py run && python3 frames.py run && python3 dust.py run && python3 known_check.py run && python3 collect.py run && python3 figure.py run ../../assets/wise-warm-dust-sun-like-stars"
  files:
    - path: findings/code/wise-warm-dust-sun-like-stars/results.json
      label: Outputs of every script below, rerun from public data on 2026-12-10 and 2026-12-11, plus the earlier known-object checks
    - path: findings/code/wise-warm-dust-sun-like-stars/inputs.py
      label: Downloads and caches the public inputs and checks the SHA-256 of the fixed reference files
    - path: findings/code/wise-warm-dust-sun-like-stars/excess.py
      label: Photosphere model, excess factors, dust temperature and luminosity, Gaia and GALAH values
    - path: findings/code/wise-warm-dust-sun-like-stars/localise.py
      label: 12 µm centroid test on the AllWISE Atlas
    - path: findings/code/wise-warm-dust-sun-like-stars/unwise_localise.py
      label: 12 µm centroid test on unWISE coadds, with the TYC 1962-296-1 control
    - path: findings/code/wise-warm-dust-sun-like-stars/chance.py
      label: Chance-alignment probability per star
    - path: findings/code/wise-warm-dust-sun-like-stars/frames.py
      label: 2010 single-exposure W3 and W4 photometry
    - path: findings/code/wise-warm-dust-sun-like-stars/dust.py
      label: Dust mass, grain collision time and the Wyatt et al. 2007 steady-state limit
    - path: findings/code/wise-warm-dust-sun-like-stars/known_check.py
      label: SIMBAD, VizieR and arXiv check
    - path: findings/code/wise-warm-dust-sun-like-stars/collect.py
      label: Gathers the outputs into results.json
    - path: findings/code/wise-warm-dust-sun-like-stars/figure.py
      label: Cutout mosaic and figure
    - path: findings/code/wise-warm-dust-sun-like-stars/sky.py
      label: Pan-STARRS1 cutouts and drawing helpers for figure.py
  repo: null
  data_inputs: "Gaia DR3 source, astrophysical-parameter, rotational-modulation and Bailer-Jones distance tables (ESA Gaia archive); AllWISE catalogue with its 2MASS J and H, AllWISE single-exposure photometry, AllWISE Atlas images and WISE band responses (IRSA); unWISE full-depth coadds (NERSC mirror, unwise.me as fallback); Castelli-Kurucz ckp00 models (STScI); GALAH DR3, chemical-clock and emission tables (VizieR); WISE and SkyMapper DR4 images (CDS hips2fits) and Pan-STARRS1 images (STScI) for the figure. The scripts hold every URL, and inputs.py holds the SHA-256 of the fixed files."
credit:
  observed_by: "NASA WISE; ESA Gaia; 2MASS; Pan-STARRS1; SkyMapper; GALAH"
  measured_by: "AllWISE and unWISE photometry and images; photosphere fit, centroid, chance-alignment and dust calculations by Adam Betka (@adambetka2)"
  found_by: "Adam Betka (@lowgmath on X, @adambetka2 on GitHub)"
data:
  survey: "AllWISE; unWISE; Gaia DR3; 2MASS; Pan-STARRS1 DR1; SkyMapper DR4; GALAH DR3"
  release: "AllWISE (2013); unWISE AllWISE full-depth coadds; Gaia DR3; SkyMapper DR4; GALAH DR3"
  usage_rules: "WISE, unWISE, Gaia, 2MASS, Pan-STARRS1, SkyMapper and GALAH data are public"
known_check:
  date: "2026-12-10"
  sources:
    - "SIMBAD TAP, 5″ cone (CDS on 2026-10-26, CfA mirror on 2026-12-10, both for all four)"
    - "VizieR, every table within 3″ (CDS on 2026-10-26 for all four; CfA mirror on 2026-12-10 for J0528+7810)"
    - "MAST Disk Detective subjects, 6″ cone (2026-10-26)"
    - "arXiv abstracts, WISEA designation and Gaia DR3 source_id (2026-12-10)"
    - "Skydex checker at J0528+7810: SIMBAD, Gaia DR3 and DR4, VSX, NED, ALeRCE, NASA Exoplanet Archive, OpenAlex (2026-12-11)"
  result: "No source studies an infrared excess, debris or a disc around any of the four. J0528+7810 and J0623+0053 have no SIMBAD entry. J2221-0909's entry, UCAC4 405-134399, cites only GALAH releases. J1655-5949's entry cites Gaia DR3 rotational modulation (Distefano et al. 2023) and a stellar string (Coronado et al. 2022). Two automated lists include stars from this sample without testing the excess: Marton et al. (2016) list J1655-5949 as a possible Class I/II young stellar object from its WISE and 2MASS colours, and Disk Detective showed J0623+0053 to volunteers (subject AWI0004nk6) with no published result. No arXiv abstract names any of the four. At J0528+7810 the Skydex checker finds no SIMBAD object within 30″ and no VSX variable within 20″; it finds the star in Gaia DR3 and its AllWISE entry in NED. ALeRCE lists four single ZTF alert detections on J0528+7810 from 2019 to 2025; I haven't examined them."
reported_to: "not yet"
---

## Evidence
Lists of four values follow the order J0528+7810, J0623+0053, J1655-5949, J2221-0909.

- Excess at 12 and 22 µm: I scaled a Castelli & Kurucz (2004) photosphere at the Gaia DR3 Teff to 2MASS J and H. The stars sit within 9% of it at 3.4 µm and 16% at 4.6 µm, then reach 7.4× to 29× at 12 µm and 31× to 196× at 22 µm.
- 12 µm light on the star: I measured the 12 µm centroid on unWISE coadds against 6 to 36 photospheric reference stars in the same images. It sits 0.08″ to 0.27″ from each star (χ² 0.18 to 4.5). The same test puts the known blend TYC 1962-296-1 at 1.38″ (χ² 61).
- Chance alignment: from the density of AllWISE sources within 1° that could hide under each star, I expect 2.3 × 10⁻⁸ to 9.1 × 10⁻⁷ chance alignments per star and 1.4 × 10⁻⁶ for all four.
- Stable through 2010: each star's median single-exposure W3 magnitude matches its AllWISE coadd within 0.031 mag. All 12 W4 frames of J0623+0053 have SNR ≥ 3, and their median, 6.73 mag, matches the coadd (6.72 mag).
- Ages: J0528+7810 and J2221-0909 are old. Gaia DR3 FLAME gives J0528+7810 8.9 Gyr, and GALAH DR3 gives J2221-0909 a chemical-clock age of 9.2 ± 1.7 Gyr, an upper limit on lithium and no Hα emission. J0623+0053 has a FLAME age of 0.9 Gyr (0.2–3.0 Gyr), and J1655-5949 rotates in 6.4 ± 0.8 d (Gaia DR3).

## Measured
| | J0528+7810 | J0623+0053 | J1655-5949 | J2221-0909 |
|---|---|---|---|---|
| G, BP−RP | 14.430, 0.882 | 14.288, 1.023 | 12.674, 1.026 | 13.551, 0.900 |
| Parallax (mas) | 0.921 ± 0.016 | 1.838 ± 0.022 | 3.801 ± 0.011 | 1.190 ± 0.018 |
| RUWE | 1.02 | 1.05 | 0.91 | 1.09 |
| Teff, log g (GSP-Phot) | 5838 K, 4.21 | 5325 K, 4.60 | 5440 K, 4.58 | 5541 K, 4.19 |
| Mass (FLAME, M☉) | 1.01 | 0.91 | 0.94 | 0.97 |
| J, H (2MASS) | 13.317, 12.998 | 12.931, 12.566 | 11.347, 10.983 | 12.405, 12.029 |
| W1, W2 | 12.894, 12.862 | 12.432, 12.363 | 10.832, 10.891 | 11.951, 11.962 |
| W3 | 9.885 ± 0.055 (SNR 19.6) | 8.884 ± 0.030 (SNR 36.5) | 8.815 ± 0.026 (SNR 41.1) | 9.479 ± 0.048 (SNR 22.5) |
| W4 | 7.700 ± 0.128 (SNR 8.5) | 6.717 ± 0.079 (SNR 13.8) | 7.170 ± 0.117 (SNR 9.3) | 7.286 ± 0.144 (SNR 7.5) |
| Excess at 3.4, 4.6 µm | 1.07, 1.12 | 1.05, 1.16 | 1.09, 1.06 | 1.04, 1.05 |
| Excess at 12 µm | 18.3 ± 0.9 | 29.4 ± 0.8 | 7.42 ± 0.18 | 10.8 ± 0.5 |
| Excess at 22 µm | 124 ± 15 | 196 ± 14 | 30.6 ± 3.3 | 73.6 ± 9.8 |
| 12 µm offset, unWISE | 0.17″ (χ² 0.65) | 0.17″ (χ² 1.6) | 0.27″ (χ² 4.5) | 0.08″ (χ² 0.18) |
| 12 µm offset, AllWISE Atlas | 0.16″ (χ² 2.6) | 0.07″ (χ² 0.21) | 0.17″ (χ² 1.0) | 0.62″ (χ² 13.5) |
| Chance alignment | 8.3 × 10⁻⁸ | 2.3 × 10⁻⁸ | 4.2 × 10⁻⁷ | 9.1 × 10⁻⁷ |
| Age, FLAME (Gyr) | 8.9 (7.9–9.9) | 0.9 (0.2–3.0) | none | 12.3 (11.1–13.4) |
| Other age data | none | none | rotation 6.4 ± 0.8 d (Gaia DR3) | GALAH DR3 chemical clock 9.2 ± 1.7 Gyr |

Excess is measured flux over the photosphere. I lower W4 by 4% for the red-source calibration. Excess errors are photometric only. χ² has 2 degrees of freedom.

## Inferred
- Distances 1053, 532, 262 and 812 pc, each within 2% (Bailer-Jones et al. 2021, geometric). Luminosities 1.47, 0.42, 0.44 and 1.98 L☉ from absolute G, without an extinction correction.
- I fit one blackbody to each star's 12 and 22 µm excess. The table assumes blackbody grains in a ring with dr/r = 0.5, and grains of 10 µm radius and density 3 g cm⁻³ for the mass.

| | J0528+7810 | J0623+0053 | J1655-5949 | J2221-0909 |
|---|---|---|---|---|
| Temperature | 237 K | 241 K | 302 K | 232 K |
| L_dust/L* | 3.5% | 7.3% | 1.4% | 2.3% |
| Blackbody radius | 1.7 au | 0.86 au | 0.56 au | 2.0 au |
| Mass in grains of 10 µm radius | 1.1 × 10²¹ kg | 6.2 × 10²⁰ kg | 5.0 × 10¹⁹ kg | 1.1 × 10²¹ kg |
| Diameter of one body of that mass | 890 km | 730 km | 320 km | 880 km |
| Grain collision time | 1.2 yr | 0.23 yr | 0.61 yr | 2.5 yr |
| Youngest allowed age | 7.9 Gyr | 0.2 Gyr | 10 Myr | 7.5 Gyr |
| L_dust/L* over the steady-state limit | 6.4 × 10⁵ | 7.9 × 10⁴ | 2.2 × 10³ | 2.9 × 10⁵ |

- Each star holds 2 × 10³ to 6 × 10⁵ times more dust than a belt in collisional steady state could keep (Wyatt et al. 2007, their fiducial belt), even at the youngest age it allows. The extreme debris discs of Moór et al. (2021) exceed the same limit by 0.8 to 25 × 10⁵. I read the dust as recent: debris from a collision between planetesimals or planetary embryos, or a recently stirred planetesimal belt.
- The grain collision time is 0.2 to 2.5 yr. A collisional cascade from larger bodies must resupply the grains; without it, the excess would fade within a few years.
- Small grains run hotter than blackbodies at the same distance, which puts the dust further out than these radii. The mass scales with grain radius and leaves out the larger bodies.
- J1655-5949 rotates faster than Hyades stars of its colour (about 10 d at 650 Myr), and I take it to be younger than the Hyades. With no age beyond that, I use 10 Myr for its limit.
- I don't claim a disc geometry, grain composition or total mass.

## Confidence
I'm confident all four excesses are real and sit on the stars. unWISE places the 12 µm light within 0.27″ of each, and every chance-alignment probability is below 10⁻⁶. The AllWISE Atlas agrees within 0.17″ for three stars but puts the J2221-0909 centroid 0.62″ from the star, mostly to the north (χ² 13.5); I can't explain the difference. A red background source inside the 99% error circle (0.55″ to 0.83″ radius) remains possible, but it would need W2 − W3 of at least 5.0, 5.3, 4.4 and 4.9 mag.

At 3.4 µm all four stars sit 4% to 9% above the model, where dust at 230–300 K adds almost nothing. I read the 3.4 and 4.6 µm excesses as a few-percent model offset plus the warm dust's own share, and I don't claim hotter dust. AllWISE flags the 4.6 µm photometry of J0623+0053, the highest at 16%, for the halo of WISEA J062318.69+005300.0 (W2 = 8.5 mag, 47″ south). It flags J1655-5949 at 3.4 and 4.6 µm for diffraction spikes. The 12 and 22 µm flags are clean for all four, and AllWISE fits each star without a blend component.

WISEA J052814.87+781011.1, a red source 25″ southwest of J0528+7810 (W1 − W3 = 4.5 mag, W4 SNR 4.3), lies about two 22 µm PSF widths away. Two red sources sit 21″ and 26″ north-northwest of J1655-5949 (W1 − W3 of 5.4 and 4.0 mag, W4 SNR 2.3 and 1.6), and its 22 µm field shows faint diffuse emission.

## Left out
- I found the four in a search of AllWISE photometry of Gaia DR3 FGK dwarfs. They're the stars that passed every cut: 12 µm centroid on the star, chance-alignment probability at most 10⁻⁶, W4 SNR of at least 7 and no hot-dust excess at 3.4 or 4.6 µm. I didn't include the search code. Six more stars passed looser cuts, and I left them out.
- My search also recovered two known excess stars, WISEA J000153.53+330250.0 (Wu et al. 2016) and WISEA J144944.62-272822.6 (ESO VISIR imaging, 2021–22).
- W4 single exposures of J0528+7810, J1655-5949 and J2221-0909 reach a median SNR of 3.0 to 3.9 per frame, too faint to follow their 22 µm flux over time.
- I didn't include my SPHEREx, NEOWISE, ZTF and TESS checks and don't quote their results.

## Open questions
- Mid-infrared imaging with JWST MIRI or an 8-m telescope would place each excess on or off its star and show whether the dust has faded since 2010. Dust with no resupply would be gone by now.
- A mid-infrared spectrum would show whether silicate grains produce the excess.
- Optical spectra of J0528+7810, J0623+0053 and J1655-5949 (lithium, Ca II H and K) would pin down their ages.

## Reproduce
- Inputs: `reproduce.data_inputs`. `inputs.py` caches every download in `run/inputs` (about 510 MB, mostly AllWISE Atlas and unWISE images) and stops on any SHA-256 mismatch in the band responses or photosphere models.
- Environment: Python 3.11.15, numpy 2.4.6, scipy 1.17.1, astropy 8.0.3, astroquery 0.4.12, requests 2.34.2, matplotlib 3.11.2, pillow 13.0.0.
- On 2026-12-10 and 2026-12-11 I reran every step for the four stars from public data. Every number on this page comes from those runs. unwise.me timed out, and `unwise_localise.py` now reads the NERSC mirror first.
- My first runs of 2026-10-27 gave the same values with two exceptions. J0623+0053 and J1655-5949 now use 0.8° Atlas cutouts like the other two stars (first run 0.4°, with 6 and 4 reference stars), which changes their Atlas centroids and chance-alignment probabilities. For J2221-0909 that probability moved from 9.11 to 9.12 × 10⁻⁷ because the AllWISE rows now come from IRSA.
- `dust.py` lists its assumptions in its docstring: Wyatt et al. 2007 eq. 20 with their fiducial belt, dr/r = 0.5, grains of 10 µm radius at 3 g cm⁻³.
- `known_check.py` needs SIMBAD and VizieR. On 2026-12-10 SIMBAD answered on the CfA mirror and VizieR only for J0528+7810, so `results.json` also keeps the 2026-10-26, 2026-12-09 and an earlier 2026-12-10 check.
- Skydex checker: commit caa4985.

## Corrections
None.
