---
parent: elg-60-j041232
id: inbound-orbit-and-distance-audit
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "ELG-60 is fast, but a recent disk launch at 578 pc requires a large positive radial velocity."
summary: "Independent PS1 and Gaia fits confirm rapid motion. The 546 km/s floor depends on distance. At 578 pc the star approaches the plane for RV below +572 km/s. In two trial potentials a crossing within 10 Myr needs RV above +600 km/s."
evidence:
  - label: Astrometry
    value: "443 CCDs in 50 transits. The five-parameter fit gives 1.695 ± 0.503 mas raw, with a 0.670 mas observing-group jackknife scale."
  - label: Rotation and vertical motion
    value: "At 578 pc the vertical component changes sign near RV +572 km/s and azimuthal motion near +658 km/s."
  - label: Distance sensitivity
    value: "Representative hydrogen-grid fits at log g 7, 7.5 and 8 give Galactic speed floors of 547, 423 and 361 km/s."
images:
  figure: findings/followups/elg-60-j041232/assets/inbound-orbit-and-distance-audit/audit.webp
  figure_caption: "Grouped Gaia leverage, daily declinations, speed floor and possible plane crossings. C marks photometry-only hydrogen fits with foreground dust. D assumes the nominal distance."
  crosshair: false
reproduce:
  command: python3 -I findings/followups/elg-60-j041232/code/inbound-orbit-and-distance-audit/audit.py
  files:
    - path: findings/followups/elg-60-j041232/code/inbound-orbit-and-distance-audit/al.csv
      label: Gaia along-scan CCD measurements
    - path: findings/followups/elg-60-j041232/code/inbound-orbit-and-distance-audit/audit.py
      label: Offline tests and figure
    - path: findings/followups/elg-60-j041232/code/inbound-orbit-and-distance-audit/det.csv
      label: Pan-STARRS detections
    - path: findings/followups/elg-60-j041232/code/inbound-orbit-and-distance-audit/extract.py
      label: Optional archive extraction
    - path: findings/followups/elg-60-j041232/code/inbound-orbit-and-distance-audit/fits.csv
      label: Atmosphere fit results
    - path: findings/followups/elg-60-j041232/code/inbound-orbit-and-distance-audit/models.py
      label: Optional Montreal atmosphere and parallax refits
    - path: findings/followups/elg-60-j041232/code/inbound-orbit-and-distance-audit/ps.csv
      label: Pan-STARRS mean PSF magnitudes
    - path: findings/followups/elg-60-j041232/code/inbound-orbit-and-distance-audit/star.csv
      label: Gaia DR4 parameters and correlations
    - path: findings/followups/elg-60-j041232/code/inbound-orbit-and-distance-audit/zt.csv
      label: ZTF astrometric offsets
  data_inputs: "Gaia DR4 3176610210722924160, DataLink EPOCH_ASTROMETRY, PS1 DR2, ZTF, parent foreground reddening, Montréal atmosphere grids."
---

## The speed floor holds at the stated distance

I recover the 545.9 km/s minimum over radial velocity at 578.5 pc. The proper motion is convincing. The star is below the plane and moving **toward** it for a broad range of radial velocities. The direction of flight matters for a proposed recent Galactic disk ejection.

The independent Gaia five-parameter fit gives (145.40, 119.29) mas/yr. Adding the measured CCD color factors gives raw parallax 1.668 ± 0.506 mas with little improvement. Deleting one of 30 observing groups at a time gives 1.411–2.076 mas for the five-parameter solution. The group jackknife scale is 33% larger than the diagonal-weight formal error. That sensitivity deserves attention for a speed threshold. I retain the published uncertainty below.

I found 89 Pan-STARRS detections over 4.32 years. Theil–Sen slopes of 34 daily medians give (+146.3, +108.0) mas/yr, independently consistent with the Gaia direction. ZTF gives (+132.6, +136.5) using 275 daily medians from 469 detections. These positions have survey-dependent scatter. The ground measurements confirm the large displacement, without resolving the parallax.

## Distance, atmosphere and selection

A positive-parallax measurement resampling gives a central 68% range of 442–743 km/s for the floor. At the catalog +2σ parallax I obtain 381 km/s. Holding the parent's blackbody angular radius fixed, I reproduce 67.6% above 500 km/s with its 0.14 dex log-radius weight and d² factor. A flat distance weight gives 52.0%. Narrowing the log-radius weight to 0.06 dex around the same ordinary-WD radius gives 11.1% with d². These are sensitivity experiments. They do not measure the probability of escape.

I used PS1 griz independently of the parent's DECam blackbody fit. With E(B−V) = 0.0384 and parallax included:

| Hydrogen grid log g | Temperature (K) | Distance (pc) | χ² | Galactic floor (km/s) |
|---:|---:|---:|---:|---:|
| 7.0 | 8,500 | 580 | 0.07 | 547 |
| 7.5 | 8,500 | 422 | 1.86 | 423 |
| 8.0 | 9,000 | 338 | 6.60 | 361 |

Pure helium at log g 7.5 gives 9,000 K, 446 pc and χ² 2.12. The lower-gravity fits are competitive. The grid, dust and photometric system matter. Four optical magnitudes cannot uniquely establish a standard-mass CO core. These fits use four magnitudes and parallax, with distance and temperature fit at each gravity. A close unresolved pair could also increase the apparent luminosity.

## The disk-ejection test

At the nominal distance, W ≈ 379.4 − 0.663 RV in km/s and z ≈ −363 pc. The motion is prograde for RV below about +658 km/s. At the speed-minimizing RV (+98 km/s), the star is still moving toward the plane. At RV = −300, 0, +98 or +300 km/s neither trial potential gives a plane crossing during the previous 100 Myr at this distance.

The smallest trial RV producing a crossing in the past 10 Myr is +622 km/s in the logarithmic model and +606 in the composite model. The corresponding space speed at +606 is about 746 km/s. Over 100 Myr and restricting the first crossing to radii 3–15 kpc, the lowest disk-relative speeds are about 605 and 595 km/s. These extrema depend on the time and radius cuts. They are neither measurements of a kick nor statements about older passages.

The finite composite potential illustrates how fragile an escape label would be. At 578 pc it gives escape speed 548 km/s and a bound interval of RV about +51 to +145 km/s. At 422 pc that expands to −253 through +449 km/s. Modest changes in halo potential readily change this near-threshold result. The logarithmic potential is used for trajectories only.

[Perets & Šubr](https://arxiv.org/abs/1202.2356) predict very few such fast dynamical ejections from ordinary massive clusters. Their velocity law describes launch speeds in a cluster frame, so plugging in a Galactocentric speed floor would misapply it. [Igoshev et al.](https://arxiv.org/abs/2209.09915) consider thermonuclear remnants and encounters, and [El-Badry et al.](https://arxiv.org/abs/2306.03914) discuss much faster double-degenerate survivors. I would keep halo membership, an older ejection and distance revision open. Spectroscopic gravity and a systemic RV corrected for gravitational redshift would immediately test the recent-launch scenario.

## Methods and limitations

I retrieved Gaia DR4 gaia_source and DataLink CCD rows, fitting along-scan positions with inverse variance weights. I compare five parameters, a free constant and the actual colour_factor_al column as an extra regressor. These are local linear diagnostics. The constant is only a proxy for chromaticity. The group jackknife omits whole observing groups separated by gaps over four days. I also drew 100,000 correlated parallax and proper motion measurements with the catalog bias held fixed. Positive-parallax inversions are measurement sensitivity checks, without a population or survey-selection model.

I used [Pan-STARRS DR2](https://catalogs.mast.stsci.edu/panstarrs/) griz mean PSF photometry and [Montréal DA and DB absolute magnitudes](https://www.astro.umontreal.ca/~bergeron/CoolingModels/), fitting distance modulus at each tabulated temperature and gravity. I compare zero and full foreground reddening, using approximate PS1 coefficients [3.61, 2.59, 1.91, 1.50] and an illustrative 0.035 mag systematic floor in quadrature. The joint grid adds a Gaussian parallax term and reoptimizes distance and temperature. The plotted colored points show photometry alone. The coarse grid comparisons do not include stellar demographics, unresolved multiplicity or bespoke post-impact evolution. The low-gravity rows are luminosity scenarios, not reliable stripped-star masses or cooling clocks.

For comparison with the parent I use heliocentric RV positive away, solar (U,V,W) = (11.1,245,7.25) km/s and solar (R,z) = (8.2,0.0208) kpc. Projecting the solar-plus-transverse velocity perpendicular to the sightline gives the minimum Galactic speed at each distance. I evaluate rotation about the Galactic center at the star’s position. Its sign can differ from the sign of Cartesian V.

I integrated backward on a −800 to +800 km/s RV grid with 0.02 Myr steps for 100 Myr. Panel D shows speed relative to local circular motion at the first backward midplane crossing. Blank regions indicate no crossing in that interval. The baseline flattened logarithmic potential has q = 0.9, core 0.2 kpc and scale speed 233 km/s. The red comparison uses a Hernquist bulge (5 × 10⁹ solar masses, 0.7 kpc), Miyamoto–Nagai disk (6.8 × 10¹⁰, 3 and 0.28 kpc) and NFW halo (scale mass 5.4 × 10¹¹, scale radius 16 kpc). These are illustrative static potentials. Neither a particular birthplace nor escape is inferred. The orbital integration uses nominal distance only.

Data credits include ESA/Gaia/DPAC, Pan-STARRS1, IRSA ZTF and the Montréal white dwarf model authors. Run models.py to regenerate the atmosphere comparison from the public tables. No ground observations were used to tighten the published Gaia errors.

The offline audit uses NumPy, SciPy and Matplotlib with Pillow. Optional archive extraction also uses Astropy and requests. Prepared with Codex assistance.
