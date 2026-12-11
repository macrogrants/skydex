---
id: hyades-two-new-companions-probable-brown-dwarf
name: Two new hidden companions in the Hyades, one a probable brown dwarf
short_description: Gaia DR4 reveals unseen companions of two Hyades red dwarfs, one a ~20 Jupiter-mass brown dwarf, and weighs a third
subtitle: Hyades (47 pc) · Gaia DR4 epoch astrometry + ground positions, Hipparcos, velocities · J0435 B 20 MJup · J0340 B 26-97 MJup · HD 30355 B 0.331 Msun
claim: 'Gaia DR4 epoch astrometry with longer baselines reveals previously unknown companions of two Hyades M dwarfs and the first inclination and dynamical mass of a third star''s known companion: 2MASS J0435+2008 B is a probable brown dwarf of 20 (+9/-5) Jupiter masses (95%: 11-42; below 75 Jupiter masses with probability ≥ 98%), LSPM J0340+1734 B has 26-97 Jupiter masses (95%), not a planet but a brown dwarf or a very small star, and HD 30355 B weighs 0.331 ± 0.008 (stat) ± 0.018 (sys) solar masses.'
claim_type: new discovery (two companions) and first dynamical mass (one known companion)
kind: substellar-and-low-mass-companions
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 68.80696337
  dec_deg: 20.13348183
  epoch_mjd: 57388.0
identifiers:
- 2MASS J04351354+2008014
- Gaia DR4 3410856112139584000
- LSPM J0340+1734
- Gaia DR4 44388010264995200
- HD 30355
- vB 114
- doi:10.5281/zenodo.25104206
images:
  figure: findings/assets/hyades-two-new-companions-probable-brown-dwarf/figure.webp
  figure_caption: 'The three companion masses (open circles: median; thick bars: 68%; thin bars: 95%). J0435 B for e < 0.95 with the colour-magnitude term; J0340 B for a log-uniform prior; HD 30355 B with statistical and systematic errors. Dotted lines: 13 Jupiter masses and 0.075 solar masses.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 2MASS J0435+2008 B
  value: 20 +9/-5 MJup
  dim: 'probable brown dwarf; 95%: 11-42 (log-uniform), 12-54 (uniform); P(< 75 MJup) ≥ 98%'
- label: LSPM J0340+1734 B
  value: 26-97 MJup (95%)
  dim: not a planet; brown dwarf P = 0.73 (log-uniform), 0.08-0.15 if stellar companions 5-10x more common
- label: HD 30355 B
  value: 0.331 ± 0.008 ± 0.018 M☉
  dim: first dynamical mass; i = 68.3 ± 0.4 ± 3.6°, P 13.1 yr, e = 0.600; replaces 0.21-0.45 M☉
- label: corrections
  value: DR4's 31-d orbit for HD 30355 is spurious
  dim: would need ~3 km/s; velocities allow ≤ 0.25 km/s; 1994 speckle point off by 4.4-5.2σ
- label: decisive tests
  value: AO imaging 2027-2030
  dim: HD 30355 B at 131-150 mas (ΔKs ≈ 3.5); J0340 B ~128 mas in 2028; J0435 low-airmass astrometry, Gaia DR5
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR2, EDR3, DR3 and DR4 (incl. DR4 epoch astrometry and RVS epoch velocities); Hipparcos and HGCA; 2MASS, UKIDSS, SDSS, Pan-STARRS1, ZTF, DECam and NEOWISE images and catalogues; APOGEE (SDSS DR17, DR19); CfA velocities of Torres, Stefanik & Latham (2026). Method and numbers: Zenodo doi:10.5281/zenodo.25104206.'
credit:
  observed_by: ESA Gaia (DPAC); Hipparcos; 2MASS, UKIDSS, SDSS/APOGEE, Pan-STARRS1, ZTF, DECam (NOIRLab), NEOWISE; CfA Digital Speedometer and TRES
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: The companions of 2MASS J0435+2008 and LSPM J0340+1734 are new here (Varun Mathur), from Gaia DR4 epoch astrometry of stars for which Gaia DR4 publishes acceleration solutions. HD 30355 B was found by radial velocities (Griffin 1988, 2012; Torres, Stefanik & Latham 2026); its first inclination and dynamical mass are new here.
data:
  survey: Gaia DR4 + archival ground astrometry and velocities
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - arXiv (web search; full text of ~60 candidate papers and 134 Gaia DR4 papers), Crossref, OpenAlex, Zenodo, GitHub (searched 2026-12-10)
  - SIMBAD bibliographies of the three stars; Gaia DR3 non-single-star tables; Washington Double Star Catalog
  - Nunez et al. 2022 and Brandner et al. 2023 (both list J0435 and J0340 as single members); Hsu et al. 2024 (J0435 spectral type)
  - Griffin 1988, 2012 and Torres, Stefanik & Latham 2026 (HD 30355 spectroscopic orbit); Patience et al. 1998 (1994 speckle measure)
  - Skydex findings ledger
  result: No companion had been reported for 2MASS J0435+2008 or LSPM J0340+1734. HD 30355 B is a known spectroscopic companion with no visual or astrometric orbit before this work. Among Hyades M dwarfs with published companions, J0435 B is to our knowledge the first substellar companion found by astrometry. The Gaia DR4 non-single-star catalogue lists further, unvetted brown-dwarf-mass candidates around Hyades tidal-tail M dwarfs. No Skydex entry covers these stars; LSPM J0340+1734 B is studied in depth in the companion entry lspm-j0340-1734-brown-dwarf-candidate-hyades.
reported_to: Zenodo preprint doi:10.5281/zenodo.25104206 (2026-12-11).
---

## Evidence
- Method: the Gaia DR4 epoch astrometry of each star is fitted directly (forward models reproduce how DR4's acceleration coefficients are defined), jointly with longer baselines: Hipparcos, the HGCA and earlier Gaia releases plus CfA velocities for HD 30355; ground positions calibrated on Gaia DR4 (2MASS, UKIDSS, SDSS, Pan-STARRS1, ZTF, DECam, NEOWISE) for the two M dwarfs. Posteriors from emcee and dynesty; profile likelihoods calibrated with simulated data sets, not Wilks' theorem.
- J0435 B: found by Gaia astrometry and checked against ground astrometry; Pan-STARRS1 curvature excludes masses below about 8 Jupiter masses; the posterior is unchanged with e < 0.99.
- J0340 B: ground astrometry alone confirms its acceleration independently of Gaia.
- Gaia focal-plane refocus steps, which can mimic an acceleration, are tested for all three stars.

## Measured
- 2MASS J0435+2008 B: 20 (+9/-5) MJup (95%: 11-42 MJup with a log-uniform prior; 12-54 with a uniform prior; e < 0.95).
- LSPM J0340+1734 B: 26-97 MJup (95%).
- HD 30355 B: m2 = 0.331 ± 0.008 (stat) ± 0.018 (sys) M☉ for the isochrone primary mass, on a 13.1-yr, e = 0.600 orbit with i = 68.3 ± 0.4 (stat) ± 3.6 (sys)°.

## Inferred
- J0435 B is a probable brown dwarf: below 75 MJup with probability ≥ 98% for all priors and model errors tried, though the profile likelihood allows 77-83 MJup at the hydrogen-burning limit (indicative p ≈ 0.1); a 13 MJup companion is not rejected (p = 0.12).
- J0340 B is not a planet; it is a brown dwarf or a very small star (brown dwarf P = 0.73 under a log-uniform prior, 0.08-0.15 if stellar companions are 5-10 times more common).
- HD 30355 B is an M3-M4 dwarf. Its orbit is inconsistent with the 1994 speckle detection (4.4-5.2σ) and shows that the 31-d orbit in DR4's adopted solution for the star is spurious.

## Confidence
The J0435 B mass class is probabilistic (P ≥ 0.98 substellar); the J0340 B class depends on the prior and is undetermined; the HD 30355 B mass is a measurement with stated statistical and systematic errors. Agreement between AI systems used in the analysis is not independent confirmation.

## Left out
HD 30355 DR4 transits without a barycentric time correction (7) or with no CCD used by AGIS (13); the Hipparcos intermediate data are approximated, not refitted (the source of the 3.6° inclination systematic).

## Open questions
- K-band adaptive-optics image of HD 30355 B at 131-150 mas in 2027.5-2030 (ΔKs ≈ 3.5).
- J0435 B: low-airmass ground astrometry in 2027-28, Gaia DR5 and near-infrared velocities.
- J0340 B: aperture masking near 128 mas in 2028 and one near-infrared velocity (in depth in lspm-j0340-1734-brown-dwarf-candidate-hyades).

## Skydex entries tested
None. No Skydex entry covers these stars (searched the full findings ledger on 2026-12-11).

## Reproduce
Full method, queries and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104206. All inputs are public.

## Corrections
