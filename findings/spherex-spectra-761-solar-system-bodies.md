---
id: spherex-spectra-761-solar-system-bodies
name: SPHEREx spectra of 761 Solar System bodies
batch_count: 761
short_description: '0.75-5 µm spectra of asteroids, Trojans, Centaurs, TNOs and comets from the public SPHEREx images, released'
subtitle: Public SPHEREx QR3 + DR1 images (IRSA) · forced PSF photometry along JPL ephemerides · 48,580 good samples · per-sample tables, spectra and code
claim: 'We release 0.75-5 µm spectra of 764 Solar System bodies from the public SPHEREx images (698 main-belt asteroids, 9 near-Earth and Mars-crossing asteroids, 16 Jupiter Trojans, 8 Centaurs, 10 trans-Neptunian objects and 23 comets), each with at least 20 good samples (median 58), and the per-sample photometry of all 782 bodies measured. Not counting one object with a doubtful orbit, 761 of the spectra have at least one bin above three standard deviations. The median signal-to-noise ratio per bin is 49 from the bin errors and 16 when each body''s own sample-to-sample scatter is included (still too high, by about 1.15 at 1-2.4 µm and up to 2.96 at 4-5 µm). Model-free aperture sums return 0.998 of the bright released fluxes and the same wavelengths; fainter fluxes are untested. The spectra show the 2.7 µm hydration band known from AKARI and ground-based work in C-complex asteroids (median depth 15.0%, 95% interval 12.8-17.3, n = 188) and not in the S complex (0.0%, -1.7 to 0.7, n = 173); they agree on average with AKARI for 56 asteroids (slope 0.95, 0.75-1.12; per-object scatter 7 points), and 16 asteroids show the band individually, 8 of them with no AKARI or other published 3 µm spectrum that we found. They also show methane ice on Pluto and Makemake and water ice on Haumea. Once star-affected exposures are removed, 4.26 µm excesses consistent with CO2 gas emission appear in all 7 comets that remain testable (5 secure, among them 3I/ATLAS and two comets with no earlier CO2 measurement that we found) and 2.7 µm H2O excesses in 5 of 8; these counts give no occurrence rate. The spectra are sparse and not simultaneous, and thermal emission is not removed. Paper, data and code: doi:10.5281/zenodo.25165860.'
claim_type: data release (independent spectrophotometry from public survey images) with population and object measurements
kind: small-body-spectra-catalogue
moving: true
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 306.63596
  dec_deg: -22.80749
  epoch_mjd: 60790.13094
identifiers:
- 134340 Pluto (coords at its first SPHEREx sample, 2025-04-25)
- 136108 Haumea, 136472 Makemake, 49 Pales, 79 Eurynome, 624 Hektor, 88P/Howell (Figure 1)
- '2.7 µm band, no earlier 3 µm spectrum found: 95 Arethusa, 146 Lucina, 177 Irma, 350 Ornamenta, 357 Ninina, 362 Havnia, 501 Urhixidur, 635 Vundtia'
- '4.26 µm CO2 secure: 3I/ATLAS, 78P/Gehrels 2, C/2024 E1 (Wierzchos), 240P/NEAT, 88P/Howell; candidates 29P/Schwassmann-Wachmann 1, 220P/McNaught'
- doi:10.5281/zenodo.25161517 (first version of this record, cited in the paper)
- doi:10.5281/zenodo.25165860
images:
  figure: findings/assets/spherex-spectra-761-solar-system-bodies/figure.webp
  figure_caption: 'Six of the 764 released spectra: bin medians with err_total bars (which include each body''s own scatter), as reflectance relative to the Sun normalised near 1.0-1.3 µm; for the comet 88P/Howell, the star-screened samples of its CO2 visit (24.6-arcsec aperture flux). Grey strips: the named bands. Thermal emission is not removed, hence the rise beyond 4 µm.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Release
  value: 764 spectra (761 with a bin above 3 sigma, excluding 2026 RY158); per-sample photometry of 782 bodies
  dim: 698 main belt, 9 NEA/Mars-crossers, 16 Trojans, 8 Centaurs, 10 TNOs, 23 comets; brightness-limited, not complete
- label: Quality
  value: median S/N per bin 49 (err), 16 (err_total)
  dim: err_total still too small by about 1.15 at 1-2.4 µm and up to 2.96 at 4-5 µm
- label: Independent check
  value: aperture/released flux 0.998 (0.983-1.013) for 52 bright exposures
  dim: wavelengths agree to 1e-6 µm in 72 of 72; fainter fluxes untested; 1036 Ganymed offset (flagged)
- label: 2.7 µm hydration band
  value: C complex 15.0% (12.8-17.3), S complex 0.0% (-1.7 to 0.7)
  dim: 56 asteroids agree with AKARI on average (slope 0.95); 16 individual detections, 8 with no 3 µm spectrum found
- label: Ices
  value: methane on Pluto and Makemake, water on Haumea; tentative 2.3 µm band on Eris
  dim: identifications known; the SPHEREx measurements are new data
- label: Comet gas
  value: CO2 at 4.26 µm in 7 of 7 testable comets (5 secure); H2O at 2.7 µm in 5 of 8
  dim: after the star screen; statements about these comets, not an occurrence rate; no production rates
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'SPHEREx Level-2 spectral images, QR3 (doi:10.26131/IRSA662) and DR1 (doi:10.26131/IRSA678) at NASA/IPAC IRSA; JPL Horizons (observer 500@-163182); JPL Small-Body Database; CALSPEC solar model; Usui et al. (2019) AKARI band depths; Gaia DR3 and AllWISE. Per-sample tables, spectra, object table and code: spherex_sso_spectra_code_data.zip and spherex_spectra_761_small_bodies_code.zip at doi:10.5281/zenodo.25165860.'
credit:
  observed_by: NASA SPHEREx (JPL/Caltech) via NASA/IPAC IRSA
  measured_by: Varun Mathur (forced photometry and spectra from the public calibrated images; analysis with Claude via Claude Code)
  found_by: 'Band identifications are known: 2.7 µm hydration in C-complex asteroids from AKARI (Usui et al. 2019) and ground-based work (Rivkin et al.; Takir & Emery 2012); 559 Nanon''s band from Rivkin et al. (2022); Pluto methane (Protopapa et al. 2017), Makemake and Eris methane (Grundy et al. 2024), Haumea water ice (Trujillo et al. 2007). 3I/ATLAS CO2 and H2O with SPHEREx: Lisse et al. (2025, 2026a,b); with JWST: Cordiner et al. (2025). Earlier CO2 in 29P, 88P and C/2024 E1 from AKARI, Spitzer, NEOWISE, Faggi et al. (2024) and Snodgrass et al. (2025). This release: Varun Mathur.'
data:
  survey: SPHEREx
  release: SPHEREx Quick Release 3 and Data Release 1 (images 2025-04-24 to 2026-11-01)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - arXiv, Crossref and IRSA holdings for SPHEREx small-body spectra (2026 December); SPHEREx team Solar System Object Catalogue plans (Geem et al. 2025; Mahlke et al. 2026)
  - AKARI 2.7 µm band depths (Usui et al. 2019); ground-based 3 µm surveys (Takir & Emery 2012; Takir et al. 2015; Rivkin et al. 2019, 2022)
  - Comet CO2 compilation of Harrington Pinto et al. (2022) and the AKARI, Spitzer and NEOWISE surveys
  - Skydex findings list (2026-12-13), incl. our spherex-c-type-asteroid-hydration-band (same photometry, re-analysed here)
  result: 'As of 2026 December no released multi-object SPHEREx small-body catalogue or asteroid spectra were found; the SPHEREx team has published spectrophotometry of 3I/ATLAS only. The 2.7 µm population result reproduces our earlier Skydex entry spherex-c-type-asteroid-hydration-band (16.1% and 0.2% for C and S types) with different code. No earlier 3 µm spectrum was found for 8 of the 16 individually detected asteroids, and no earlier CO2 measurement for 78P, 240P and 220P, though not every survey could be checked.'
---

## Evidence
- Forced PSF photometry at the JPL Horizons position seen from SPHEREx in every covering exposure (aperture sums for comets); 63,761 exposure-detector samples, 48,580 good.
- Second route: 72 samples of 12 bodies re-measured on IRSA cutouts with a plain aperture; bright fluxes agree to 0.998, wavelengths to 1e-6 µm.
- Repeat pairs of main-belt samples set the empirical error scale of err_total; S-complex depths calibrate the sparse-depth errors (depth27_err_cal).

## Confidence
Population results are computed; single-object depths and single bins rest on few samples and need the calibrated errors. Comet results describe the comets that pass the star screen, not a rate.

## Reproduce
Every table rebuilds from the released per-exposure tables with the code at https://doi.org/10.5281/zenodo.25165860; re-running the extraction needs the SPHEREx images from IRSA.
