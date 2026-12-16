---
parent: tess-galah-ucac4-301-056063-roap
id: independent-pixel-and-spectrum-audit
title: "Independent re-reduction confirms the 64.97 d^-1 signal on the star and its HD 101065-like line spectrum; the 2019 data do not show it"
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-16
summary: "Re-reduced from the raw pixels: 64.967 d^-1 at 449 ± 32 ppm (S99) and 244 ± 38 ppm (S35), on the target in both sectors. The excess lines correlate with HD 101065 at r = 0.69. Sector 8 shows 15 ± 34 ppm where 74-98 is predicted; no rotation signal."
reproduce:
  command: python3 findings/followups/tess-galah-ucac4-301-056063-roap/code/independent-pixel-and-spectrum-audit/audit.py /path/to/tess-galah-ucac4-301-056063-roap
  files:
    - path: findings/followups/tess-galah-ucac4-301-056063-roap/code/independent-pixel-and-spectrum-audit/audit.py
      label: Pixel photometry, frequency fits, pixel maps, Sector 8 alias test, line strengths, HD 101065 cross-correlation, Gaia epoch tests, figure
    - path: findings/followups/tess-galah-ucac4-301-056063-roap/code/independent-pixel-and-spectrum-audit/audit_numbers.json
      label: Numbers from audit.py, as the script wrote them
    - path: findings/followups/tess-galah-ucac4-301-056063-roap/code/independent-pixel-and-spectrum-audit/longterm_photometry.py
      label: Rotation search in ASAS-SN Sky Patrol V3 and Gaia DR4 G epoch photometry, with the lunar-phase test
    - path: findings/followups/tess-galah-ucac4-301-056063-roap/code/independent-pixel-and-spectrum-audit/longterm_numbers.json
      label: Numbers from longterm_photometry.py
    - path: findings/followups/tess-galah-ucac4-301-056063-roap/code/independent-pixel-and-spectrum-audit/asassn_nightly.csv
      label: ASAS-SN nightly median relative flux per camera and band (ppt)
  data_inputs: "Raw files under data/ of the parent's bundle (github.com/Belzedar94/tess-galah-ucac4-301-056063-roap, commit 6d64575): TESScut cubes for Sectors 35 and 99, TESS-SPOC and QLP light curves, GALAH DR4 spectra of the target and 12 twins, the ESO UVES spectrum of HD 101065, Gaia DR4 epoch astrometry and RVS epochs. None of the parent's code or outputs is used. Also the ASAS-SN Sky Patrol V3 light curve of star 116304087 (release 85548276addd484b, serve id db0f41e10a70de2f, fetched 2026-12-16)."
evidence:
  - label: Pulsation, Sector 99 (200 s)
    value: "64.9674 ± 0.0020 d^-1, 449 ± 32 ppm (14 sigma) in a 3x3-pixel aperture; amplitude at the 79.03 d^-1 alias 47 ppm (noise level 40 ppm)"
  - label: Pulsation, Sector 35 (600 s)
    value: "64.9698 ± 0.0049 d^-1, 244 ± 38 ppm; frequency difference from Sector 99 is -0.0024 ± 0.0053 d^-1"
  - label: Amplitudes corrected for exposure smearing
    value: "349 ± 55 ppm (2021) and 466 ± 33 ppm (2026); they differ by 1.8 sigma"
  - label: Where the signal is
    value: "Signal centroid within 0.12 px (S99) and 0.12 px (S35) of the WCS position of the star; the brightest other star in the cutout, 3.4-3.8 px away, shows -0.11 ± 0.18 and 0.25 ± 0.24 e-/s against 1.46 and 0.84 e-/s on the target"
  - label: Sector 8 (2019, 1800 s)
    value: "15 ± 34 ppm at the pulsation frequency, where 74-98 ppm is predicted from the later amplitudes (1.7 to 2.4 sigma low)"
  - label: Rare-earth lines against 12 twins
    value: "Nd III 5677, 5802, 5845, 5851, 6550 and 6690: 53, 46, 48, 50, 71 and 26 mA (twin medians 3-6 mA); Eu II 6645: 73 mA (twins 9 mA)"
  - label: Match to HD 101065
    value: "Target minus twin median correlates with the HD 101065 spectrum at r = 0.69 (5655-5870 A) and 0.63 (6480-6735 A); the twins reach at most 0.11"
  - label: Temperature check
    value: "H-alpha and H-beta wing levels of the target lie inside the range of the twins (Teff 6375-6455 K) in all six windows"
  - label: Rotation, long timescales
    value: "Gaia G (151 epochs, 5.2 yr): no significant period at 0.5-2000 d, amplitudes of 1.5-2 ppt excluded. ASAS-SN (12.6 yr): only a 29.5 d lunar systematic of 5.7 ppt, absent in Gaia G (0.29 ± 0.23 ppt)"
  - label: Gaia DR4 epoch astrometry
    value: "Unmodelled scatter 0.18 mas per transit (formal errors 0.027 mas); no unique orbital period (best peak at 365 d); third scan-angle harmonic 0.11 ± 0.03 mas"
---

## Findings

This is an audit of the parent finding from its raw inputs. We wrote new code for the photometry, the spectral comparison and the Gaia tests. The parent's main claims hold: the 22.16-min signal is real, it is on the star in both sectors, and the star has a rare-earth line spectrum like that of HD 101065. Two things weaken the roAp reading somewhat, and one limits the audit. They are listed under "What does not fit".

![Audit summary: amplitude spectra, pixel maps, Nd III lines and cross-correlation with HD 101065](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/followups/tess-galah-ucac4-301-056063-roap/assets/independent-pixel-and-spectrum-audit/audit-summary.png)

- **The signal.** From the TESScut pixels (3x3 aperture on the pixel that holds the star, background from the faintest quarter of the pixels, 0.3 d running-median filter) we get 64.9674 ± 0.0020 d^-1 at 449 ± 32 ppm in Sector 99 and 64.9698 ± 0.0049 d^-1 at 244 ± 38 ppm in Sector 35. The parent's 3x3 values are 484 and 292 ppm, so the two reductions agree within the errors. The archive light curves give 243 ± 29 ppm (TESS-SPOC PDCSAP, Sector 35) and 442 ± 37 ppm (QLP, Sector 99). cuPeriod's automatic pre-whitening of the Sector 99 light curve returns this one frequency and stops.
- **The alias.** In the 200-s data the amplitude at 79.03 d^-1 is 47 ppm, which is the noise level (40 ppm). The true frequency is 64.97 d^-1.
- **One frequency for five years.** The two sectors agree to -0.0024 ± 0.0053 d^-1. The lower amplitude in Sector 35 is mostly exposure smearing: a 600-s exposure reduces a 22-min sinusoid to 0.70 of its amplitude and a 200-s exposure to 0.96. Corrected, the amplitudes are 349 ± 55 and 466 ± 33 ppm.
- **Stable within a sector.** In the four continuous segments of Sector 99 the amplitude is 436, 419, 534 and 422 ppm (errors 52-77), and the phase stays within 0.2 rad.
- **Nothing else in the spectrum.** After removing the peak, no residual peak in Sector 99 reaches four times the local noise (highest: 138 ppm at 151.7 d^-1). The residual amplitude is 77 ppm at twice the frequency and at most 119 ppm within 1.5 d^-1 of the peak.
- **On the star, not the neighbour.** We fitted a sinusoid at the pulsation frequency to every pixel. The signal sits on the target's pixels in both sectors, although the field is rotated between them (panel b). The brightest other star in the cutout is about twice as bright as the target and 3.4-3.8 px away; it shows no signal. The per-cadence background shows none either (0.03 ± 0.06 e-/s per pixel in Sector 99). This does not test a companion within the same pixel, which the parent leaves open.
- **The line spectrum.** Measured against the 12 GALAH twins in the bundle, the target has Nd III and Eu II lines 5 to 18 times stronger than the twin medians, Fe lines about a third weaker and the O I triplet 2.4 to 3 times weaker. Two Nd III lines that the parent does not list, 6550.23 and 6690.83 A, are also strong (71 and 26 mA).
- **A blind comparison with HD 101065.** We subtracted the twin median from the target spectrum and correlated what is left with the UVES spectrum of HD 101065, broadened to the GALAH resolution. The correlation peaks at r = 0.69 and 0.63 in two bands. Each twin, treated the same way, gives at most 0.11. The excess absorption is therefore a line pattern like that of HD 101065 across hundreds of angstroms, not a handful of selected lines.
- **Temperature.** The H-alpha and H-beta wings of the target match the twins, so the star is near 6400 K whatever the reddening. That is the temperature of the coolest known roAp stars.

## What does not fit

- **Sector 8 (2019).** At 1800-s cadence the signal should appear aliased and reduced to 0.21 of its amplitude, so 74-98 ppm. The QLP light curve gives 15 ± 34 ppm. That is 1.7 to 2.4 sigma below the prediction: not a contradiction, but the 2019 data do not add a third epoch, and the amplitude may have been lower then.
- **No rotation signal and no sidebands.** The Sector 35 PDCSAP light curve has no peak above 108 ppm between 0.06 and 5 d^-1 (typical level 34 ppm). On longer timescales, the Gaia DR4 G-band epochs (151 of 170 after 5-sigma clipping; 5.2 yr, scatter 1.4 ppt) show no significant period between 0.5 and 2000 d (false-alarm probability 0.56); injected sinusoids of 1.5 to 2 ppt would have been found. ASAS-SN (see below) is less sensitive and adds nothing. About 70% of roAp stars show rotational light variation (Holdsworth et al. 2024), and many show sidebands split by the rotation frequency. Their absence is consistent with a very slow rotator, as HD 101065 is, or with a pole-on view. It gives no support either.
- **ASAS-SN shows a 29.5 d signal, but it is the Moon.** The Sky Patrol V3 light curve (4,379 good g and V measurements on 1,607 camera-nights over 12.6 yr) has a strong peak at 29.54 d with an amplitude of 5.7 ± 0.4 ppt. It is not stellar: the period is the synodic month, the star is brightest at new moon and faintest at full moon in each of the five cameras, and Gaia G shows 0.29 ± 0.23 ppt at that period. With this systematic and season-to-season camera offsets of up to 15 ppt, ASAS-SN only excludes rotational amplitudes above 6 to 8 ppt.
- **The Gaia excess noise has no orbit behind it yet.** With nssvet, a single-star fit to the 158 usable transits leaves 0.18 mas of scatter per transit, against formal errors of 0.027 mas. A circular-orbit search finds no unique period: the best peak is at 365 d, which is degenerate with the parallax, and peaks near 47, 76 and 131 d are almost as high. The residuals carry a third scan-angle harmonic of 0.11 ± 0.03 mas. That pattern is what a marginally resolved pair, or a calibration error on a bright star, would produce. The 68 Gaia RVS velocities (median error 4.3 km/s) are consistent with a constant (chi-square 88.0 for 67 degrees of freedom, p = 0.044).

## Prior literature

We checked on 2026-12-16 whether the star is already known as chemically peculiar or variable. It is not.

- **SIMBAD** (CfA mirror; the Strasbourg site was unavailable): UCAC4 301-056063 is a plain star with no spectral type and two references, both GALAH data releases (Buder et al. 2018, 2021).
- **VizieR** (CfA mirror), within 30 arcsec: no entry in the Renson & Manfroid (2009) catalogue of Ap and Am stars, the AAVSO VSX (version 2026-10-18), Skiff's spectral classifications, the Ghazaryan et al. (2018, 2019) catalogues of chemically peculiar and roAp stars, the Hummerich et al. (2020) LAMOST sample, or any table of Balona (2022), which lists known and new roAp stars and delta Scuti stars above 60 d^-1 from TESS 2-min data. Within 5 arcsec: no entry in the Gaia DR3 variability tables, the ATLAS variable-star catalogue or the Fetherolf et al. (2023) TESS 2-min variability catalogue.
- **TESS roAp searches.** The two systematic searches (Holdsworth et al. 2021, 2024) used 2-min data; their tables are not in VizieR and we did not check them directly. The star is not in LAMOST DR11, so it is outside the sample of the one published roAp search in 200-s images (arXiv:2604.19255).
- **Other searches for HD 101065 analogues in GALAH.** The star is not among the candidates of Pinho (2026, doi:10.5281/zenodo.25245136), which required a Gaia RUWE below 1.4, and no other Skydex finding names it.
- **Where the frequency sits.** The roAp range is usually given as 0.7 to 3.6 mHz (Holdsworth et al. 2021). At 0.752 mHz this star is at its low end, next to HD 177765 (0.707 mHz), which its discoverers describe as evolved off the zero-age main sequence. The GALAH surface gravity of the target (log g = 3.7) fits that picture.
- **Not done.** A full-text search of ADS for the star's identifiers (the site asked for a human check) and a search of all VizieR catalogues at once (refused by the mirror).

## Checks and limits

- **The data are the parent's copies.** The audit machine could not reach MAST, so the pixel files, spectra and Gaia tables are those in the parent's bundle. The FITS headers name STScI/MAST, NASA Ames and MIT/QLP as origins, but we did not download the files again or compare checksums with the archives.
- **Line identifications.** The wavelengths of the Nd III and Eu II lines are from memory of the standard roAp line lists, not from a VALD query. The cross-correlation with HD 101065 does not depend on them.
- **HD 101065 template.** The UVES spectrum is in the observatory frame and was normalised with a running upper envelope. The +2 km/s shift of the correlation peak is therefore not a velocity measurement.
- **Not done.** No spectral disentangling was possible: there is one HERMES epoch, and the bundle holds no Gaia RVS epoch spectra. The test the parent proposes, time-resolved spectroscopy of the Nd III lines, remains the decisive one, together with imaging inside 0.5 arcsec.
- **Tools.** cuPeriod 1.4.0 for the pre-whitening cross-check and nssvet (development version) for the Gaia epoch astrometry; everything else is numpy, scipy and astropy. The analysis was run with Claude (Anthropic).
