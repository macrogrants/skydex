---
parent: elg-54-wdj095721
id: triplet-covariance-and-profile
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "Both DESI nights confirm the Ca II triplet. Asymmetry is secure, eccentricity is not measured."
summary: "Independent cframe extraction gives summed S/N 13.0 and 8.4, or 15.5 combined with continuum covariance. The profiles are asymmetric. A shifted pair of peaks alone cannot establish e = 0.19 or put all the gas inside the adopted Roche radius."
evidence:
  - label: Triplet fluxes
    value: "20.03, 28.53, 24.73 in 10⁻¹⁷ erg s⁻¹ cm⁻² within ±15 Å."
  - label: Sky controls
    value: "Maximum summed S/N 2.36 across 50 sky-fiber exposures."
  - label: Outer radius
    value: "For 0.65 solar masses and 160 km/s the 1.18 solar-radius boundary occurs at 29.6°."
images:
  figure: findings/followups/elg-54-wdj095721/assets/triplet-covariance-and-profile/audit.webp
  figure_caption: "Target spectrum, velocity stack, tentative blue feature and sky controls. The stack is illustrative. Profile fits use individual line pixels."
  crosshair: false
reproduce:
  command: python3 -I findings/followups/elg-54-wdj095721/code/triplet-covariance-and-profile/audit.py
  files:
    - path: findings/followups/elg-54-wdj095721/code/triplet-covariance-and-profile/audit.py
      label: Offline tests and figure
    - path: findings/followups/elg-54-wdj095721/code/triplet-covariance-and-profile/extract.py
      label: Optional archive extraction
    - path: findings/followups/elg-54-wdj095721/code/triplet-covariance-and-profile/lines.csv
      label: Selected DESI pixels and weights
    - path: findings/followups/elg-54-wdj095721/code/triplet-covariance-and-profile/sky107867.csv
      label: First night sky controls
    - path: findings/followups/elg-54-wdj095721/code/triplet-covariance-and-profile/sky109541.csv
      label: Second night sky controls
  data_inputs: "DESI DR1 iron cframes 107867 and 109541, B8 R8 Z8. ESA Gaia DR4 gaia_source for host cross-check."
---

## What survives

I independently retrieved the [DESI DR1 reduced exposures](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/exposures/), selecting TARGETID 39633126514756589 in the fibermap on both nights. The broad, asymmetric triplet in a hot DA is compelling evidence for circumstellar gas. A gaseous debris disk is my leading interpretation. These observations leave the eccentricity, detailed gas origin and dust content open.

## Independent line measurements

I retained unmasked positive-weight pixels, fit a common linear continuum over 8340–8800 Å excluding ±17 Å around all three lines, and integrated the excess over ±15 Å. The parent’s line-error code sums pixel variances while holding the fitted continuum fixed. I added the continuum coefficient covariance, including the covariance between different lines, and combined the two flux vectors by generalized least squares.

| Exposure | S/N by line, increasing wavelength | S/N of summed flux |
|---|---|---:|
| 107867 | 6.04, 11.27, 7.02 | 13.01 |
| 109541 | 4.84, 6.05, 4.62 | 8.39 |

The combined 15.46 is a different statistic from 17.51 in quadrature. Neither should be interpreted as a survey-wide Gaussian significance. Across half-widths of 8, 12, 15 and 18 Å and continuum degrees 1–2 I get 12.95–17.11. Pixel noise is treated as independent conditional on the continuum. The 25 clean sky positions per night give dispersions 1.07 and 0.85. Adjacent fiber 4393 gives −1.26 and +0.35, while 4395 gives strong absorption. A common sky residual looks unlikely.

## What the gas profile tells us

The tabulated thin ratio 0.11:1:0.56 has χ² = 49.1 after fitting one scale to three fluxes. Exact equality gives 6.60 for two degrees of freedom. Saturation is plausible, but the ratio alone does not exclude optically thick stellar activity. [FR Cnc](https://academic.oup.com/mnras/article/421/1/132/989561) is an example with a similar chromospheric triplet ratio. Hα is in net absorption in my windows. The 5168 Å excess at ±5 Å gives 4.25 and 1.76 in the two exposures. Treat its identification as tentative.

I fit two phenomenological Gaussians in velocity with a separate amplitude, baseline and slope per line and exposure. Freeing the width and strength ratio relative to a symmetric pair improves χ² by 84.5 overall and 55.9 and 15.8 separately. The broad component hits the 230 km/s width bound in the combined fit. This is a shape diagnostic, with no physical eccentricity calibration.

The quoted peaks at −190 and +130 km/s are symmetric around −30 km/s. A photospheric RV of 4 ± 106 km/s minus the parent's estimated 33 km/s gravitational redshift is consistent with that midpoint. The apparent 30/160 asymmetry relative to zero can therefore disappear in the stellar rest frame. Nonuniform emissivity is another degree of freedom. Multi-epoch [velocity tomography](https://arxiv.org/abs/2110.05533) would test for evolving asymmetry.

For the stated outer velocity, r = GM sin² i / v² gives 1.59 solar radii at 35°, outside the adopted 1.18. Keeping that edge inside requires i below about 29.6° under these assumptions. Neither the inclination nor the projected edge identification is measured independently. I have not established novelty, a census count or an infrared excess.

The offline audit uses NumPy, SciPy and Matplotlib with Pillow. Optional archive extraction also uses Astropy and requests. Prepared with Codex assistance.
