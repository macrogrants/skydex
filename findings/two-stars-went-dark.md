---
id: two-stars-went-dark
name: 'Two stars that went dark for years: one came back, the other was still dark in 2025'
short_description: 'Two faint southern stars vanished in 2016-17; one was back by 2024, the other was still dark in June 2025'
claim: 'Two stars went dark for years, seen independently by Gaia, DECam, VISTA and WISE. Gaia DR4 5339891817928969728 (G 17.8, probably a K dwarf) was steady for 3.0 years, last recorded by Gaia on 7 September 2017 and missed from 20 October 2017 on. In i it was 3.5 mag fainter in March 2018, had mostly returned by January 2021 and was normal in January and May 2024. Gaia DR4 5333664562011214208 (G 18.9, reddened, already fading) was last recorded on 20 May 2016, was gone from DECam images by 19 January 2017 and was still more than 3.4 mag down in i on 18 June 2025. While hidden it brightened at 4.6 micron in 2020 and 2021. Dust in front of the stars is our interpretation, not shown by a spectrum; for the second star the end of a long outburst of a young star is not excluded.'
claim_type: 'candidate: two long, deep fades of catalogued stars (no published report found as of 2026-12-26)'
kind: stars hidden for years, probably by dust
uat:
- Variable stars
- Circumstellar dust
moving: false
discoverer: Haden Wasserbaech (@spartanhaden)
discovered_date: '2026-12-24'
batch_count: 2
viewer: figure
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  figure: findings/assets/two-stars-went-dark/figure.webp
  figure_caption: 'Top: DECam images in i, 16 arcsec wide, north up, east left; red marks point at the star. Middle: brightness, fainter downwards. Zero is the normal level: March 2016 in i for star 1, March and April 2016 for star 2 (when it had already faded a little); in Ks 2016-17 for star 1 and 2000 (2MASS) for star 2. Open triangles are 3-sigma limits; star 1 is still faintly seen (4 to 5 sigma) on those two nights. Grey circles: ATLAS monthly medians around their own average; the small yearly wave is probably an image effect. Blue ticks: Gaia passed over the star and did not record it. Bottom: light at 3.4 and 4.6 micron, yearly for star 1 (1 is the level up to 2017; the last point covers 2021 to 2024; the open circle is spoiled by a bright neighbour and is not used) and half-yearly for star 2 (1 is the level up to January 2016).'
coords:
  ra_deg: 168.964049
  dec_deg: -57.59871
  epoch_mjd: null
identifiers:
- Gaia DR4 5339891817928969728
- 2MASS 11155138-5735553
- Gaia DR4 5333664562011214208
- 2MASS 11322499-6250063
summary_rows:
- label: Star 1, light lost in i
  value: 3.5 mag on 29 March 2018
  dim: more than 4.2 mag on 30 January 2020
- label: Star 1, hidden
  value: 2.1 to 3.4 years
  dim: 0.36 mag down in January 2021, normal in January 2024
- label: Star 2, light lost in i
  value: more than 4.4 mag
  dim: 13 nights from March 2018 to June 2025 together
- label: Star 2, hidden
  value: at least 8.4 years
  dim: January 2017 or earlier to June 2025
- label: Light lost in Ks
  value: 1.5 to 2.4 and 1.8 to 2.3 mag
  dim: star 1 against 2016-17, star 2 against 2000; March 2018 to May 2019
- label: Star 2 at 4.6 micron while hidden
  value: about 1.5 to 2 times its old light
  dim: January 2020, January 2021, July 2021
reproduce:
  command: 'cd findings/code/two-stars-went-dark/ && uv run --with numpy,pandas,scipy python check_numbers.py'
  files:
  - path: findings/code/two-stars-went-dark/README.md
    label: What each file is, how the tables were made, and one value known to be wrong
  - path: findings/code/two-stars-went-dark/check_numbers.py
    label: Works out every quoted number
  - path: findings/code/two-stars-went-dark/decam_i.csv
    label: DECam images used and four measurements of each
  - path: findings/code/two-stars-went-dark/gaia.csv
    label: Every predicted Gaia passage, recorded or not
  - path: findings/code/two-stars-went-dark/near_infrared.csv
    label: VISTA, 2MASS and Spitzer magnitudes, with star 2's infrared neighbour
  - path: findings/code/two-stars-went-dark/wise.csv
    label: Yearly WISE light, two measurements
  - path: findings/code/two-stars-went-dark/wise_halfyear_star2.csv
    label: Star 2 and its neighbour at 3.4 micron every half year
  - path: findings/code/two-stars-went-dark/neowise_star2.csv
    label: Star 2 in single WISE exposures, half-year medians against 137 field stars
  - path: findings/code/two-stars-went-dark/vista_ks.csv
    label: VISTA Ks on every night, two measurements
  - path: findings/code/two-stars-went-dark/atlas_star1.csv
    label: ATLAS monthly medians of star 1
  - path: findings/code/two-stars-went-dark/decam_r_star2.csv
    label: The r images that limit when star 2 went dark
  - path: findings/code/two-stars-went-dark/make_figure.py
    label: Draws the figure
  - path: findings/code/two-stars-went-dark/stamps.json
    label: The DECam cut-outs in the figure
  repo: null
  data_inputs: Public survey data, listed under data. Raw images are not attached.
credit:
  observed_by: ESA Gaia (DPAC); DECam; VISTA (VVVX); WISE and NEOWISE; ATLAS; 2MASS
  measured_by: Haden Wasserbaech, working with Claude AI agents
  found_by: Haden Wasserbaech, working with Claude AI agents
data:
  survey: Gaia DR4; DECam; VISTA VVVX; WISE and NEOWISE; ATLAS; 2MASS
  release: Gaia DR4 epoch photometry, table of all sources and scanning law; DECam calibrated images from the NOIRLab archive, 2013 to 2025 (programmes 2016A-0189, 2016A-0327, 2018A-0369, 2018B-0122, 2019A-0060, 2020A-0415, 2021B-0325, 2023A-643849, 2024B-441839 in i; 2013A-0609, 2016A-0327, 2016B-0279 in r); VVVX DR1 catalogue at the VISTA Science Archive and VVVX tile images from the ESO archive, 2016 to 2019 (ESO programme 198.B-2004); unWISE coadds up to 2024; unTimely catalogue; NEOWISE single-exposure table, 2014 to 2024; ATLAS forced photometry, 2022 to 2026; 2MASS point sources; Spitzer Enhanced Imaging Products
  usage_rules: 'Public data. Gaia: ESA Gaia mission, processed by the Gaia DPAC (CC BY-NC 3.0 IGO, credit required). DECam images: NOIRLab Astro Data Archive; Dark Energy Camera, Cerro Tololo Inter-American Observatory. VISTA: ESO public survey VVVX (Saito et al. 2024), read through the VISTA Science Archive (Cross et al. 2012) and as images from the ESO Science Archive Facility (CC BY 4.0). unWISE: Lang 2014, Meisner et al. 2017, from WISE and NEOWISE (Wright et al. 2010, Mainzer et al. 2014). unTimely: Meisner et al. 2023 (doi:10.26131/IRSA580), and the NEOWISE-R single-exposure source table, via the NASA/IPAC Infrared Science Archive, which is funded by NASA and operated by the California Institute of Technology. ATLAS: Tonry et al. 2018, Smith et al. 2020, Shingles et al. 2021; normal light from ATLAS-REFCAT2 (Tonry et al. 2018). 2MASS: Skrutskie et al. 2006. Spitzer: Enhanced Imaging Products, via VizieR.'
known_check:
  date: '2026-12-26'
  sources:
  - Skydex, 26 December, 2,627 entries by Gaia number (DR4 and DR2), 2MASS name and position; its pull requests and issues, and GitHub code, by Gaia number and 2MASS name
  - ADS full text, 26 December, by Gaia number and by 2MASS and coordinate names
  - Zenodo, 26 December, by Gaia number, with a published star of the same kind as control; files of 12 records on dimming stars, among them the 46,337 stars of Juenemann 2026 (doi:10.5281/zenodo.25637048)
  - arXiv, 26 December, by Gaia number and by subject
  - VizieR (all tables, 3 arcsec), 24 December; the 27,076 Gaia Science Alerts up to January 2025
  - AAVSO VSX through VizieR, 26 December, with UW Cen as control
  - SIMBAD was offline on 26 December; on 24 December it listed neither star
  - Spectra in SDSS DR20 and the ESO archive, 24 December
  result: 'No report of either fade found, and neither star is in VSX (nearest listed variables 1.1 and 0.6 arcmin away). Gaia DR4 marks both as variable, as it does about 15% of nearby stars of the same brightness. No spectrum found. Not checked: the Transient Name Server.'
reported_to: not yet
---

## Plain-language summary
Two stars that the Gaia space telescope had been recording disappeared, and other telescopes found them gone too. One came back after two to three years. The other was still missing after more than eight. Dust probably moved in front of them, but the second star may instead be a young star whose long outburst ended.

## Introduction
Young stars and R Coronae Borealis stars are often hidden by their own dust for months or years. For other stars it is reported less often; examples are VVV-WIT-08 (Smith et al. 2021), a G star (Flink 2026, doi:10.5281/zenodo.25562509), Gaia17bpp (Tzanidakis et al. 2023), ASASSN-24fw (Forés-Toribio et al. 2025; Zakamska et al. 2026), an M dwarf (Wolk & Guillochon 2026, arXiv:2612.21476), a red dwarf (Taubenheim 2026, doi:10.5281/zenodo.24845834; Flanagan 2026, doi:10.5281/zenodo.25250432) and a K giant (Branthin 2026, doi:10.5281/zenodo.24833409; Apples 2026, doi:10.5281/zenodo.24912342; Ajmera 2026, doi:10.5281/zenodo.25246799). Closest to these two are [Gaia DR4 6847340813826419200](https://skydex.org/gaia-dr4-6847340813826419200) (Rhys Sullivan; Apples 2026; Skarada 2026, doi:10.5281/zenodo.25370843), which also brightened at 4.6 micron, [J181254.05-192612.1](https://skydex.org/j1812-1926-decade-opaque-occultation) (Jacob West-Roberts), [2MASS J16350982-4342364](https://skydex.org/2mass-j16350982-4342364), which sank behind hot dust (Owen Colegrove), and [six Milky Way stars](https://skydex.org/vanished-stars-hendrik) that faded by 3 mag or more in the infrared, one of which came back (Hendrik).

## Methods
We searched Gaia DR4 for stars recorded regularly and then missed for half a year or more. The search is unfinished. Four separate programs measured the DECam images, three the WISE images, two the VISTA images. Losses are in magnitudes: 2.5 mag fainter leaves 10% of the light, 5 mag leaves 1%. i is far-red light, Ks is infrared light at 2.2 micron.

## Results
| | Star 1 | Star 2 |
|---|---|---|
| Gaia DR4 | 5339891817928969728 | 5333664562011214208 |
| RA, Dec (degrees) | 168.96405, -57.59871 | 173.10404, -62.83509 |
| Gaia G, BP-RP | 17.83, 1.4 | 18.92, 2.5 |
| Last recorded by Gaia | 7 September 2017 | 20 May 2016 |
| Later Gaia visits, all missed (in brackets: visits that recorded over 75% of similar stars nearby) | 27 (26) | 41 (31) |
| Loss in i, dark (mag) | 3.5 on 29 March 2018; over 4.2 on 30 January 2020 | over 3.3 to 4.5 on each of 13 nights, March 2018 to June 2025 |
| Loss in i, later (mag) | 0.36 in January 2021; 0.0 in January and May 2024; 0.07 in December 2024 | still dark |
| Loss in Ks (mag) | 1.5 ± 0.2 on 31 March 2018; 2.4 ± 0.1 in March to May 2019 | 2.0 ± 0.2 in March 2018; 1.8 to 2.3 up to May 2019 |
| 3.4 micron, 2018-19 | about 40% lost (3 to 4 sigma) | about half lost |
| 4.6 micron | no fade, probably brighter since 2020 | 10 to 15% lost in 2018, then flares |

**Star 1** (roughly 1.5 kpc away) had varied by only 0.011 mag between Gaia visits. ATLAS shows no second deep fade: none of 39 monthly medians from February 2022 to November 2026 is more than 0.2 mag below the usual level, but it misses the star for two to four months every year.

**Star 2** (distance unknown) was already fading before Gaia lost it: in March 2016 it was 0.2 to 0.3 mag fainter in r than in February 2013. On average about 1% of its i light, or a faint neighbour's, is left.

At 4.6 micron star 2 rose to about 1.5 to 1.7 times its old light in January 2020 and January 2021, 1.8 to 2.1 times in July 2021, and 1.4 to 1.5 times in July 2023. The lower numbers take its old light from Spitzer, the higher ones (and the figure) from WISE, which blends it with its neighbour. In July 2020 and January 2022 it was back near or below the old level. On 22 January 2021, a day before the second flare was seen, it was more than 3.8 mag down in i. The flares give more 4.6 micron light than star 2 did before it was hidden, so something besides the star shines there. Warm dust fits.

## Ruled out
| Explanation | Evidence against it |
|---|---|
| Gaia mix-up | gone in DECam too; nearest other Gaia source 5.9 (star 1) and 5.1 arcsec (star 2) away |
| Bad images | 60 to 280 field stars per image steady to 0.01 to 0.03 mag |
| The star moved | proper motions of 8 (star 1) and 6 (star 2) milliarcseconds a year |
| Star 2's neighbour flared | the centre of the blended light moved back towards star 2 each time |
| Ordinary interstellar dust alone (star 1) | the loss in Ks was 0.41 ± 0.05 of the loss in i (two days apart); such dust gives 0.19. The test is weaker if the little i light left was scattered light |

## Limits
- Dust is our inference; we found no spectrum. A grey cover plus dust glowing at roughly 1,150 to 1,450 K also fits the 2018 data of both stars, so the colours do not tell us the grain size.
- Also inference: the 4.6 micron light favours hot dust close to each star over a cold disc passing far away.
- WISE blends star 1 with a much brighter star 12 arcsec away, and star 2 with an equally bright infrared star 4.2 arcsec east, which was steady until mid-2020; we assume it stayed so. The changes are surer than the percentages.
- Star 2 may be young: it is reddened and near the star-forming region IC 2944. We cannot exclude that a long outburst of a young star ended in 2016, although before the fade it showed little extra infrared light (Spitzer, 3.6 minus 4.5 micron: 0.12 mag).
