---
id: v991-her
name: 'V991 Her: a giant star that faded for decades, then regained most of its light'
short_description: Giant star that faded for decades, gave under half its 2014-17 light in 1990-93, and had mostly recovered by 2016
claim: 'V991 Her (HD 170052), a known variable K0 giant 203 pc away that turns once in 20.2 days, was 0.84 to 1.0 mag fainter in 1990-93 (Hipparcos, Tycho) than in 2014-17 (Gaia), with B-V the same to within about 0.1 mag. Harvard plates show it fading in blue light by 0.6 to 0.8 mag from 1900-15 to 1985-89, more than any of 25 other giants on the same plates. 41 Gaia velocities show no companion at the 20-day period: under 0.02 solar masses, unless the orbit is seen almost face-on. The cause is open.'
claim_type: new behaviour of a known variable star
kind: giant star with a century-long change of brightness
uat:
- Late-type giant stars
- Starspots
- Variable stars
moving: false
discoverer: Haden Wasserbaech (@spartanhaden)
discovered_date: '2026-12-23'
viewer: figure
images:
  cutout: null
  fov_arcsec: 180
  survey: auto
  figure: findings/assets/v991-her/figure.webp
  figure_caption: 'Top: brightness compared with 2014-17, fainter downwards. Circles: Harvard plates in blue light, medians of 4 to 10 years. Small dots and diamond: Hipparcos points and their median. Pentagon: Bordeaux meridian circle. Squares: ASAS-3, yearly. Triangles: Gaia, yearly. Grey: 25 other giants on the same plates. Bottom left: brightness over the 20.18-day turn in 1991 and in 2014-15, each shifted so that its peak is at 0.5. Bottom right: Gaia velocities over the same turn; dashed, what a companion of 0.08 solar masses would cause (star of 1.5 solar masses).'
coords:
  ra_deg: 276.731276
  dec_deg: 15.151424
  epoch_mjd: null
identifiers:
- V991 Her
- HD 170052
- HIP 90417
- Gaia DR4 4509748684813694720
summary_rows:
- label: 1990-93 against 2014-17
  value: 0.84 to 1.0 mag fainter
  dim: Hipparcos, Tycho and Gaia; range over four analyses and three bands
- label: 1900-15 to 1985-89
  value: faded by 0.6 to 0.8 mag
  dim: Harvard plates, blue light; none of 25 other giants faded by more than 0.2 mag
- label: 2014-17 against 1900-15
  value: about 0.2 mag fainter
  dim: blue light, good to about 0.1 mag
- label: Companion at 20.18 days
  value: K < 0.8 km/s, M sin i < 0.02 solar masses
  dim: 41 Gaia velocities, 95%; for a star of 1 to 2.5 solar masses
reproduce:
  command: 'cd findings/code/v991-her/ && uv run --with numpy,pandas python check.py'
  files:
  - path: findings/code/v991-her/README.md
    label: What each file is, four separate analyses compared, and details left out of this page
  - path: findings/code/v991-her/check.py
    label: Recomputes the numbers from the tables here
  - path: findings/code/v991-her/plates.csv
    label: V991 Her and 25 other giants on 2,474 Harvard plates
  - path: findings/code/v991-her/giants19.csv
    label: The 19 extra giants, with Gaia numbers
  - path: findings/code/v991-her/like_giants.csv
    label: 3,721 steady giants of like colour in Hipparcos, Tycho and Gaia
  - path: findings/code/v991-her/hipparcos.csv
    label: Hipparcos brightness, 1990-93
  - path: findings/code/v991-her/bordeaux.csv
    label: Bordeaux meridian circle brightness, mean epoch 1998.6
  - path: findings/code/v991-her/asas3_yearly.csv
    label: ASAS-3 yearly brightness and 20-day wave
  - path: findings/code/v991-her/gaia_brightness.csv
    label: Gaia DR4 brightness on every visit
  - path: findings/code/v991-her/gaia_velocities.csv
    label: Gaia DR4 velocities
  - path: findings/code/v991-her/stars.csv
    label: V991 Her and the six main comparison giants, with Gaia, Hipparcos and Tycho magnitudes
  - path: findings/code/v991-her/make_figure.py
    label: Draws the figure
  - path: findings/code/v991-her/build_data.py
    label: How the tables were made (needs the raw downloads)
  repo: null
  data_inputs: Public archive data, listed under data. ASAS-3 is given as yearly values only; no plate images are attached.
credit:
  observed_by: Harvard College Observatory plates (DASCH); ESA Hipparcos and Tycho; Bordeaux meridian circle; ASAS; ESA Gaia (DPAC)
  measured_by: Haden Wasserbaech, working with Claude AI agents
  found_by: Haden Wasserbaech, working with Claude AI agents, in a search of 58,096 stars for changes of brightness between Hipparcos and Gaia. The star was already known as variable from Hipparcos (ESA 1997), and its 20.18-day period from ASAS (Kiraga 2012).
data:
  survey: DASCH; Hipparcos and Tycho; M2000; ASAS-3; Gaia DR3 and DR4
  release: DASCH DR7; Hipparcos and Tycho catalogues with epoch photometry (ESA 1997); M2000 catalogue (VizieR I/272); ASAS-3 V photometry; Gaia DR3 synthetic photometry; Gaia DR4 source table, epoch photometry and epoch velocities
  usage_rules: 'Public data. This work has made use of data provided by Digital Access to a Sky Century @ Harvard (DASCH), which has been partially supported by NSF grants AST-0407380, AST-0909073, and AST-1313370; work on DASCH Data Release 7 received support from the Smithsonian American Women''s History Initiative Pool (Grindlay et al. 2012, arXiv:1211.1051). Hipparcos and Tycho: ESA 1997, SP-1200. M2000: Rapaport et al. 2001, A&A 376, 325. ASAS: Pojmanski 1997, Acta Astronomica 47, 467; 2002, Acta Astronomica 52, 397. Gaia: ESA Gaia mission, processed by the Gaia DPAC (CC BY-NC 3.0 IGO, credit required). Catalogues read through VizieR, CDS, Strasbourg (doi:10.26093/cds/vizier).'
known_check:
  date: '2026-12-26'
  sources:
  - Skydex (all entries and code files of 2026-12-26; pull requests on GitHub), by Gaia number, names and position
  - ADS full text, arXiv, OpenAlex full text, Zenodo and GitHub code, by the names V991 Her, HD 170052 and HIP 90417
  - AAVSO VSX (copy at VizieR), GCVS, ASAS-SN variable stars and all other VizieR tables within 30 arcsec; a web search
  result: 'Known before: the variability (Hipparcos; also in Adelman 2001); the 20.18-day period, published by Kiraga 2012 from ASAS data as a rotating X-ray star, possibly semi-regular (V amplitude at least 0.36 mag); near-equal periods in three automatic catalogues: ASAS variable stars (20.30 days, classed as a Cepheid), Richards et al. 2012 (20.17 days, from ASAS) and Dubath et al. 2011 (20.2 days, from Hipparcos); a range of V 8.72 to 9.95 and the type RS (VSX); X-rays (ROSAT; Freund et al. 2022); the type SRD: (semi-regular, uncertain) in the GCVS; one spectrum study of the surface composition, which takes the star as semi-regular (Pozhath & Lambert 2024). We found no description of the fade on old plates, of the size of the recovery, or of the missing companion. The star is also in Griffin 1971, Eggen 1976, 1977 and 1979, and Shectman et al. 1983; we could not open those scans. SIMBAD was offline, so its reference list was not checked.'
reported_to: not yet
---

## Plain-language summary
V991 Her is an orange giant star about 660 light-years away. Old photographs show it fading slowly over decades. In 1990-93 it gave less than half of the light it gave in 2014-17, by when it had mostly recovered. Why is not known.

## Introduction
Hipparcos found the star variable. Kiraga (2012) published its 20.18-day period and listed it as an X-ray star whose brightness changes as it turns, noting that the height of the wave changes and that a semi-regular (pulsating) star was also possible. The General Catalogue of Variable Stars lists it as semi-regular, marked uncertain, and Pozhath & Lambert (2024) studied it as one. The AAVSO index calls it an RS Canum Venaticorum star: a spotted star in a close pair. We take the 20 days as the turn of a spotted star: a giant of only 6 to 7 solar radii should pulsate in about a day, not in 20 (our estimate).

## Methods
On 2,474 Harvard plates the star was compared with up to 25 giants that Gaia shows to be steady. The plates shrink differences in brightness by 10 to 20%; the figure is corrected for this. Hipparcos and Tycho brightnesses were tied to Gaia with 3,721 steady giants of like colour. AI agents did four analyses with separate code, one of them blind; the ranges below cover all four, with and without that correction.

## Results
- **Fading:** clear by the 1930s; about 0.2 mag below the 1900-15 level by 1950, 0.4 to 0.5 by the early 1980s, 0.6 to 0.8 by 1985-89 (blue light).
- **Faintest seen:** 1990-93, about V 9.5 to 9.6 averaged over the 20-day wave (single points reach 10.0), against 8.63 in 2014-17. Our data have gaps of several years after 1954, 1993 and 2009, so the true minimum may have been missed.
- **Return:** still 0.46 ± 0.06 mag below the 2014-17 level around 1998.6 (Bordeaux), V 8.9 to 9.1 in 2003-09 (ASAS-3), highest measured level in 2014-16, yet about 0.2 mag below 1900-15 in blue light. Gaia then saw it fade by 0.13 mag to 2019. We have no reliable later value.
- **20-day wave:** 0.5 to 0.6 mag peak to peak in 1990-93, 0.2 to 0.5 in 2003-09, about 0.1 or less in 2014-19. It does not simply follow the brightness: on the plates of 1980-89, with the star already 0.4 to 0.8 mag down, it was under 0.3 mag.

## Ruled out

| Explanation | Why not |
|---|---|
| Fault of the plates | The star fades by 0.67 mag against 25 giants; measured the same way, none of them fades by more than 0.14. After 1965 most plates (207 of 235) are from one series; in it the star fades by 0.35 mag from 1965-78 to 1985-89, no giant by more than 0.04 |
| Fault of Hipparcos | Three separately calibrated bands agree (0.95 to 0.97 mag); the steady giants scatter by 0.006 (Hp), 0.02 (VT) and 0.05 (BT) |
| Ordinary dust | It would redden B-V by about 0.3 mag; the measured change is 0.01 ± 0.08 |
| Close companion star | 0.08 solar masses in an edge-on 20-day orbit would swing the velocity by ±3 to ±6 km/s; the scatter is 0.49 |

## Discussion
The cause is open. Spots at 3,500 K on a 4,750 K star would have to cover roughly 60 to 70% of the visible disc in 1990-93, averaged over a whole turn, or up to nearly 80% if the star was free of spots in 1900-15 (our estimate). In the spotted giants IL Hya and XX Tri, which change by up to about one magnitude, temperature changes from spots explain only about half and one third of the change in luminosity (Oláh et al. 2014), and the spot-free brightness of XX Tri has itself risen (Kővári et al. 2025). Dust with large grains dims all colours alike and is not excluded. Similar stars are known: Tang et al. (2010) found three K giants that changed by about one magnitude on Harvard plates and proposed dust or stellar evolution. Tang (2012, Harvard thesis) reported a larger group, some of them single stars, and suggested very strong spots or newly formed dust.

With no close companion found, the RS Canum Venaticorum label is doubtful.

Limits: the four analyses share the same archives. On the plates, three of the 25 giants seem to brighten by 0.3 to 0.5 mag about 1950 (top of the figure), which we cannot explain; none fades like V991 Her. Up to 3% of random orbits would be face-on enough to hide a star. Orbits longer than about four years are not tested.
