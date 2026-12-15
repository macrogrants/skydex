---
parent: elg-59-j221208
id: plate-motion-and-disk-crossing
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "A 1950 plate confirms ELG-59’s motion. Its rotation sign and ejection channel remain open."
summary: "I recover the source 0.23″ from the predicted 1950 position and confirm the 473 km/s nominal floor. At 924 pc its rotation flips at RV −12 km/s. A recent disk crossing is possible. Low gravity is plausible but the mass is uncertain."
evidence:
  - label: Plate and astrometry
    value: "A3KE on 1950-07-16, 20 field checks. Gaia colour-factor fit 1.072 ± 0.262 mas raw."
  - label: Direction
    value: "Slightly retrograde at RV zero. The speed-minimizing RV of −206 km/s is retrograde at nominal distance."
  - label: Plane crossing
    value: "At RV zero, 1.38 Myr ago at 8.64 kpc, 554–555 km/s relative to disk rotation."
images:
  figure: findings/followups/elg-59-j221208/assets/plate-motion-and-disk-crossing/audit.webp
  figure_caption: "Group omissions, PS1 and ZTF daily positions, speed versus distance, and conditional midplane crossings. The colored points in C use the hydrogen grid with full foreground dust."
  crosshair: false
reproduce:
  command: python3 -I findings/followups/elg-59-j221208/code/plate-motion-and-disk-crossing/audit.py
  files:
    - path: findings/followups/elg-59-j221208/code/plate-motion-and-disk-crossing/al.csv
      label: Gaia along-scan CCD measurements
    - path: findings/followups/elg-59-j221208/code/plate-motion-and-disk-crossing/audit.py
      label: Offline tests and figure
    - path: findings/followups/elg-59-j221208/code/plate-motion-and-disk-crossing/det.csv
      label: Pan-STARRS detections
    - path: findings/followups/elg-59-j221208/code/plate-motion-and-disk-crossing/extract.py
      label: Optional archive extraction
    - path: findings/followups/elg-59-j221208/code/plate-motion-and-disk-crossing/fits.csv
      label: Atmosphere fit results
    - path: findings/followups/elg-59-j221208/code/plate-motion-and-disk-crossing/models.py
      label: Optional Montreal atmosphere and parallax refits
    - path: findings/followups/elg-59-j221208/code/plate-motion-and-disk-crossing/plate.csv
      label: POSS-I astrometric residuals
    - path: findings/followups/elg-59-j221208/code/plate-motion-and-disk-crossing/plate.py
      label: Optional plate centroid extraction
    - path: findings/followups/elg-59-j221208/code/plate-motion-and-disk-crossing/ps.csv
      label: Pan-STARRS mean PSF magnitudes
    - path: findings/followups/elg-59-j221208/code/plate-motion-and-disk-crossing/star.csv
      label: Gaia DR4 parameters and correlations
    - path: findings/followups/elg-59-j221208/code/plate-motion-and-disk-crossing/zt.csv
      label: ZTF astrometric offsets
  data_inputs: "Gaia DR4 1777818394110147840, DataLink EPOCH_ASTROMETRY, POSS-I O A3KE, PS1 DR2, ZTF, parent SDSS DR18 and dust, Montréal cooling tables."
---

## The motion is real

I retrieved [POSS-I O plate A3KE](https://archive.stsci.edu/cgi-bin/dss_search?v=poss1_blue&r=333.034654&d=18.501573&e=J2000&h=4&w=4&f=fits&c=none) and propagated Gaia back to 1950.54. A thresholded four-pixel centroid is only 0.23 arcsec from prediction after subtracting the median residual of 20 brighter field stars. The predicted displacement is 8.86 arcsec. This is a displaced point source. The star would move only about 0.000003 arcsec during the 12-minute exposure.

Theil–Sen slopes of daily medians from 74 PS1 detections over 4.30 years give (−25.2, −134.6) mas/yr, supporting Gaia (−19.65, −130.79). For 2,438 ZTF detections across 950 days I get (−4.4, −126.2). ZTF clearly sees the southward motion but its east component differs materially. These are absolute catalog positions without local differential calibration.

I recover the parent’s constant-offset raw parallax of 1.104 ± 0.263 mas from 692 CCDs in 80 transits. Using Gaia's actual color factors improves χ² from 672.0 to 660.9 at equal dimension. Omitting 34 groups one at a time gives 0.998–1.198 mas in this fit. The high proper motion is much more precise than the distance.

## The kinematic qualification

The corrected catalog parallax gives 924 pc and a 472.7 km/s Galactic speed floor. A +2σ parallax gives 623 pc and 287.6 km/s. Holding the parent’s blackbody angular radius and 0.14 dex log-radius weight fixed, I recover 26.8% above a 500 km/s floor with d² weighting and 16.2% with flat distance weighting. These are conditional probabilities for the floor.

At 924 pc the azimuthal velocity vanishes near heliocentric RV −11.8 km/s and is negative at zero. The assertion of established non-retrograde motion fails. At 623 pc the transition moves to −91 km/s. W changes sign near −627 km/s at nominal distance. A recent disk departure is geometrically plausible for a wide range of RVs.

For RV zero the two potentials agree on a midplane crossing 1.38 Myr ago. Even minimizing over the trial RVs for crossings at R = 3–15 kpc gives about 553–555 km/s relative to disk rotation at the nominal distance. This applies only if the last crossing was the launch. An old halo orbit can also cross the plane.

## Stellar and formation tests

I added the parent's five SDSS PSF measurements to independent PS1 griz, using E(B−V) = 0.0432. At full dust the hydrogen grid joint fits give:

| log g | Temperature (K) | Distance (pc) | χ² | Galactic floor (km/s) |
|---:|---:|---:|---:|---:|
| 7.0 | 17,000 | 972 | 9.1 | 502 |
| 7.5 | 17,000 | 682 | 9.3 | 323 |
| 8.0 | 20,000 | 559 | 15.7 | 249 |

A helium grid also fits at log g 7, 16,000 K and 953 pc (χ² 6.2). Excess luminosity relative to a standard DA is credible. Neither a unique 0.35–0.45 solar-mass remnant nor a DA classification follows from these colors. Low gravity, an unresolved pair and an unusual atmosphere deserve spectroscopy.

[Perets & Šubr](https://arxiv.org/abs/1202.2356) find a sparse high-speed tail in massive cluster scattering, with intact fast binaries especially rare in their simulations. Applying that population result as a hard cutoff to compact remnants would be inappropriate. If the nominal distance and a recent disk launch hold, a surviving single remnant from a thermonuclear event merits investigation alongside dynamical encounters. [Igoshev et al.](https://arxiv.org/abs/2209.09915) discuss the overlapping channels, while [El-Badry et al.](https://arxiv.org/abs/2306.03914) show how extreme some double-degenerate survivors can be. A systemic RV corrected for gravitational redshift, abundances and gravity are decisive next measurements.

## Methods and limitations

I retrieved Gaia DR4 gaia_source and DataLink CCD rows, fitting along-scan positions with inverse variance weights. I compare five parameters, a free constant and the actual colour_factor_al column as an extra regressor. These are local linear diagnostics. The constant is only a proxy for chromaticity. The group jackknife omits whole observing groups separated by gaps over four days. I also drew 100,000 correlated parallax and proper motion measurements with the catalog bias held fixed. Positive-parallax inversions are measurement sensitivity checks, without a population or survey-selection model.

I used [Pan-STARRS DR2](https://catalogs.mast.stsci.edu/panstarrs/) griz mean PSF photometry and [Montréal DA and DB absolute magnitudes](https://www.astro.umontreal.ca/~bergeron/CoolingModels/), fitting distance modulus at each tabulated temperature and gravity. I compare zero and full foreground reddening, using approximate PS1 coefficients [3.61, 2.59, 1.91, 1.50] and an illustrative 0.035 mag systematic floor in quadrature. The joint grid adds a Gaussian parallax term and reoptimizes distance and temperature. The plotted colored points show photometry alone. The coarse grid comparisons do not include stellar demographics, unresolved multiplicity or bespoke post-impact evolution. The low-gravity rows are luminosity scenarios, not reliable stripped-star masses or cooling clocks.

For comparison with the parent I use heliocentric RV positive away, solar (U,V,W) = (11.1,245,7.25) km/s and solar (R,z) = (8.2,0.0208) kpc. Projecting the solar-plus-transverse velocity perpendicular to the sightline gives the minimum Galactic speed at each distance. I evaluate rotation about the Galactic center at the star’s position. Its sign can differ from the sign of Cartesian V.

I integrated backward on a −800 to +800 km/s RV grid with 0.02 Myr steps for 100 Myr. Panel D shows speed relative to local circular motion at the first backward midplane crossing. Blank regions indicate no crossing in that interval. The baseline flattened logarithmic potential has q = 0.9, core 0.2 kpc and scale speed 233 km/s. The red comparison uses a Hernquist bulge (5 × 10⁹ solar masses, 0.7 kpc), Miyamoto–Nagai disk (6.8 × 10¹⁰, 3 and 0.28 kpc) and NFW halo (scale mass 5.4 × 10¹¹, scale radius 16 kpc). These are illustrative static potentials. Neither a particular birthplace nor escape is inferred. The orbital integration uses nominal distance only.

Data credits include ESA/Gaia/DPAC, Pan-STARRS1, IRSA ZTF and the Montréal white dwarf model authors. Run models.py to regenerate the atmosphere comparison from the public tables. No ground observations were used to tighten the published Gaia errors.

The offline audit uses NumPy, SciPy and Matplotlib with Pillow. Optional archive extraction also uses Astropy and requests. Prepared with Codex assistance.
