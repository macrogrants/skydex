---
id: white-dwarfs-hubble-ultraviolet-in-step
name: 'Two spinning white dwarfs brighten in ultraviolet and visible light at the same point of the spin, not in opposite phase'
short_description: Hubble ultraviolet light of two spinning white dwarfs peaks at the same point of the spin as their visible light
claim: 'In public Hubble data the near-ultraviolet light of two spinning white dwarfs rises and falls in step with their visible light, which other telescopes measured at other times. WDJ0412+7549 (spin 2.29 hours): a fitted sine wave has 4.8 ± 0.2 % to either side of the mean in the ultraviolet (3.8 ± 0.5 % in a more cautious analysis) and 2.75 ± 0.09 % in g. The ultraviolet maximum comes 0.010 ± 0.010 cycle after the visible one (0.043 ± 0.015 in the more cautious analysis; 1 sigma, clock error included). SDSS J1529+2928 (spin 38.1 minutes) shows a dip, not a sine wave: it falls to 6.1 ± 0.6 % below its mean in the ultraviolet and 4.4 ± 0.2 % in g, at the same phase to ± 0.015 cycle (1 sigma). Opposite phase, expected for one possible cause in each star, is not seen. The colours of WDJ0412+7549 are consistent with one cool spot; a large, slightly hotter region is not excluded. We found no earlier publication of either ultraviolet curve.'
claim_type: 'measurement: ultraviolet light curves of two known stars, from archive data taken by other teams'
kind: spinning white dwarfs with spots
uat:
- White dwarf stars
- Stellar rotation
- Starspots
- Ultraviolet astronomy
moving: false
discoverer: Haden Wasserbaech (@spartanhaden)
discovered_date: '2026-12-23'
viewer: figure
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  figure: findings/assets/white-dwarfs-hubble-ultraviolet-in-step/figure.webp
  figure_caption: 'Left and middle: brightness over the spin in the ultraviolet (Hubble, blue) and in visible light (ZTF g, orange, 2018 to 2025), two cycles shown. Points are averages. Curves are a fitted sine wave for WDJ0412+7549 and two waves (one and two per spin) for SDSS J1529+2928, which shows a dip that a single sine misses. Dashed: the ultraviolet curve upside down, as opposite phase would look. Hubble missed the part of the cycle of WDJ0412+7549 from 0.55 to 0.85. Right: size of the fitted sine wave by wavelength (1 nm = 10 angstroms) for WDJ0412+7549 (black) and SDSS J1529+2928 (purple), with models for WDJ0412+7549 of one region cooler (solid) or hotter (dotted) than the rest.'
coords:
  ra_deg: 63.19263
  dec_deg: 75.82852
  epoch_mjd: null
identifiers:
- WD J041246.85+754942.26
- Gaia DR4 551153263105246208
- SDSS J152934.98+292801.9
- Gaia DR4 1273456463234876288
summary_rows:
- label: WDJ0412+7549, ultraviolet
  value: 4.8 ± 0.2 % to either side of the mean (fitted sine)
  dim: Hubble STIS, 1,750 to 3,100 angstroms, 2026-04-01; 3.8 ± 0.5 % if every orbit gets its own level and all share a drift
- label: WDJ0412+7549, visible
  value: 2.75 ± 0.09 % (g), 2.24 ± 0.07 % (r)
  dim: ZTF, 2018 to 2025
- label: WDJ0412+7549, ultraviolet maximum after the visible one
  value: +0.010 ± 0.010 cycle
  dim: 1 sigma, with the clock error of 0.008; +0.043 ± 0.015 if every orbit gets its own level and all share a drift
- label: SDSS J1529+2928, ultraviolet
  value: dip to 6.1 ± 0.6 % below the mean
  dim: Hubble COS, 2,455 to 2,899 angstroms, 2017-07-13; fitted sine 4.0 ± 0.5 %
- label: SDSS J1529+2928, visible
  value: dip to 4.4 ± 0.2 % (g) and 4.1 ± 0.1 % (Gaia G) below the mean
  dim: ZTF and Gaia DR4; fitted sine 3.0 ± 0.1 % and 2.8 ± 0.1 %. Kilic et al. (2015) published 2.95 ± 0.04 % in blue light
- label: SDSS J1529+2928, ultraviolet minimum after the visible one
  value: -0.001 ± 0.015 cycle
  dim: 1 sigma, against ZTF g, with the clock error of 0.008
reproduce:
  command: 'cd findings/code/white-dwarfs-hubble-ultraviolet-in-step/ && uv run --with numpy python check.py'
  files:
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/README.md
    label: What each file is, archive quality flags, other treatments of the data
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/check.py
    label: Rebuilds every number
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/numbers.json
    label: Its results
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/make_figure.py
    label: Draws the figure
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/hubble_wdj0412.csv
    label: Hubble counts of WDJ0412+7549 in 100-second steps, six wavelength ranges
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/hubble_j1529.csv
    label: Hubble counts of SDSS J1529+2928 in 100-second steps
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/hubble_gd356.csv
    label: The same for the third star, GD 356
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/optical_wdj0412.csv
    label: ZTF light curve of WDJ0412+7549
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/optical_j1529.csv
    label: ZTF and Gaia light curves of SDSS J1529+2928
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/optical_gd356.csv
    label: ZTF light curve of GD 356
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/model_bands.csv
    label: Hydrogen model atmospheres averaged over the bands
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/archive_fluxes.csv
    label: Fluxes in the archive's own spectra of WDJ0412+7549
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/pointing_wdj0412.csv
    label: Hubble's pointing record during the three exposures of WDJ0412+7549
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/extract_pointing.py
    label: Pointing files to that table (needs the files from MAST)
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/extract_hubble.py
    label: Hubble event files to counts (needs the files from MAST)
  - path: findings/code/white-dwarfs-hubble-ultraviolet-in-step/extract_optical.py
    label: ZTF and Gaia downloads to tables
  repo: null
  data_inputs: Public Hubble time-tag files from MAST (listed in the README); ZTF and Gaia DR4 light curves. The event files are not attached.
credit:
  observed_by: NASA/ESA Hubble Space Telescope, programmes 18100 (PI A. Elms), 14736 (PI M. Kilic) and 16719 (PI N. Walters); ZTF; ESA Gaia (DPAC)
  measured_by: Haden Wasserbaech, working with Claude AI agents
  found_by: 'Haden Wasserbaech, working with Claude AI agents. The Hubble observations were designed by the teams of Elms and Kilic to answer this question. The opposite-phase prediction for metal spots: Dupuis et al. (2000). Spin, type and temperature of WDJ0412+7549: Elms et al. (2023). Spin and dark spot of SDSS J1529+2928: Kilic et al. (2015).'
data:
  survey: Hubble (STIS, COS); ZTF; Gaia DR4
  release: Hubble time-tag exposures of 2026-04-01 (programme 18100), 2017-07-13 (14736) and 2023-01 and 2023-04 (16719), from MAST; ZTF public light curves (through the SNAD viewer); Gaia DR4 epoch photometry
  usage_rules: 'Public data. Based on observations made with the NASA/ESA Hubble Space Telescope, obtained from the Mikulski Archive for Space Telescopes at the Space Telescope Science Institute, which is operated by the Association of Universities for Research in Astronomy, Inc., under NASA contract NAS 5-26555. ZTF: Bellm et al. 2019, Masci et al. 2019; Samuel Oschin 48-inch Telescope, Palomar Observatory, supported by the U.S. National Science Foundation; read through the SNAD mirror (Malanchev et al. 2023). Gaia: ESA Gaia mission, processed by the Gaia DPAC (CC BY-NC 3.0 IGO, credit required). Model spectra: Koester 2010, Tremblay & Bergeron 2009, through the SVO theory server.'
known_check:
  date: '2026-12-26'
  sources:
  - ADS full text by star name, Gaia number, Hubble programme number and topic; arXiv (both 2026-12-26)
  - Skydex entries and pull requests by name, Gaia number and position (2026-12-26)
  - Zenodo and GitHub code search by star name and exposure name (2026-12-26)
  - VizieR (Harvard mirror) at both positions; VSX through VizieR (2026-12-26)
  - Abstracts of the Hubble proposals; STScI visit status of programmes 18100 and 14736 (2026-12-26); Elms et al. 2023 and 2026, Kilic et al. 2015, Wilson et al. 2019
  result: 'No publication of the ultraviolet light curve of either star was found. The teams that took the data may be preparing papers. Two Skydex entries list the known visible periods of these stars, not the ultraviolet (white-dwarf-periodic-candidates-gaia-dr4-ztf-tess, ztf-dr24-hats-30m-compact-stars-survey). Precedent: Hoard et al. (2018), the spotted white dwarf BOKS 53856. For the third star, GD 356, the PhD thesis of N. Walters (University College London, 2023) shows folded Hubble curves; we know it only from search-engine extracts and compared nothing with it. The opposite-phase prediction of Dupuis et al. (2000) is quoted from Kilic et al. (2015) and Wilson et al. (2019). Not checked: SIMBAD (offline on 2026-12-26), conference talks and posters.'
reported_to: not yet
---

## Plain-language summary
Some white dwarfs get brighter and dimmer as they spin, because one side is darker. For two of them, a cause has been proposed (a different one for each star) that would make the ultraviolet light brightest when the visible light is faintest. Hubble measured the ultraviolet on one day per star, other telescopes the visible light at other times. Folded on the spin, the two rise and fall together, as an ordinary cool spot would do.

## Introduction
Elms et al. (2023) proposed that a weak magnetic field stops the gas on one side of WDJ0412+7549 from churning; Hubble proposal 18100 (Elms 2025) expects opposite phases in that case. For SDSS J1529+2928, Kilic et al. (2015) suggested metals gathered in a dark spot, and cited the opposite-phase prediction that Dupuis et al. (2000) made for the much hotter star GD 394, there between extreme-ultraviolet and visible light. Hubble later followed GD 394 itself through its cycle and found its far-ultraviolet light constant to about 1 % (Wilson et al. 2019).

## Methods
We counted Hubble's photons in 100-second steps and folded them on the spin clock from ZTF (and Gaia for SDSS J1529+2928). The same code finds a wave in step in a third star, GD 356 (3.2 ± 0.1 %, against 1.1 % in g); we had no published value to compare it with.

## Results
The wave of WDJ0412+7549 grows from 3.7 ± 0.3 % at 3,000 angstroms to 7.5 ± 0.6 % at 1,875. One cool spot on a hydrogen atmosphere (8,546 K, log g 8.25) fits all seven bands (chi-square 5.0 for 5 degrees of freedom); so does a hemisphere about 130 K hotter (7.1). SDSS J1529+2928 shows the same dip in both kinds of light.

**Ruled out**

| Alternative | Why |
|---|---|
| Opposite phase | no better than a star that does not vary: chi-square (misfit, lower is better) 2,139 against 109 in step (WDJ0412+7549; 95 against 58 with a free level and slope for every orbit), 187 against 118 (SDSS J1529+2928) |
| Star drifting in the narrow slit (WDJ0412+7549) | Hubble's pointing record: in each exposure the star stayed within 8 milliarcseconds of its commanded place; the slit is 200 wide. The wave also stays with a free level for every orbit (5.0 ± 0.3 %), with a shared drift on top (3.8 ± 0.5 %), or with a free slope for every orbit (3.5 ± 0.6 %) |

## Discussion
BOKS 53856, a much hotter white dwarf with dark spots, also varies about twice as much in the ultraviolet as in visible light (Hoard et al. 2018). That paper discusses metals in the spots as a cause, so a larger ultraviolet wave does not by itself exclude metals.

Limits:
- **WDJ0412+7549:** three of six orbits gave no data, and the archive marks all six "guide star acquisition failed", including the three we used. Those three miss 30 % of the cycle, and only one of them covers the fainter half. Hubble's focus can also change during an orbit and alter the light lost at the narrow slit; the pointing record does not show this, only the fits with a drift allow for it. With a shared drift the ultraviolet maximum comes 0.043 ± 0.015 cycle late, nearly 3 sigma, and we cannot explain it. The observatory plans to repeat both visits, from 28 December 2026; they will test this result.
- **SDSS J1529+2928:** the test covers only 2,455 to 2,899 angstroms. Metals blocking light at shorter wavelengths might brighten this range and visible light together; that is not tested. That the ultraviolet varies more is a 2 sigma result.
- We calculated no magnetic or metal models; the spot model ignores darkening towards the star's edge.
