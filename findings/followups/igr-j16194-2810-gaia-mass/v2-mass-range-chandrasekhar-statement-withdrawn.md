---
parent: igr-j16194-2810-gaia-mass
id: v2-mass-range-chandrasekhar-statement-withdrawn
title: "Version 2: compact-object mass now a range, 1.17-1.27 solar masses; 'below the Chandrasekhar mass' withdrawn; eclipse 16.7 d"
name: "Version 2: compact-object mass now a range, 1.17-1.27 solar masses; 'below the Chandrasekhar mass' withdrawn; eclipse 16.7 d"
kind: follow-up
author: Varun Mathur (@twobitapps)
date: '2026-12-13'
summary: "Version 2 of our IGR J16194-2810 paper. Mass 1.17-1.27 solar masses for a 0.99 solar-mass giant (was 1.27 +- 0.02), no single value; massive white dwarf not excluded dynamically; Hinkle et al. inclinations disfavoured, not excluded; eclipse 16.7 d (was 15.9)."
evidence:
- label: Paper
  value: "Mathur 2026, Gaia Weighs the Compact Object in IGR J16194-2810. First published 2026-12-13 as https://doi.org/10.5281/zenodo.25157503 (version 1). Always the latest version: https://doi.org/10.5281/zenodo.25157502 (concept DOI). Updated version (v2): https://doi.org/10.5281/zenodo.25161156"
- label: Compact-object mass
  value: "For a 0.99 solar-mass giant, 1.17-1.27 solar masses, set by the velocity-amplitude scale: 1.27 +- 0.02 on Gaia's velocities, 1.17 on those of Hinkle et al., 1.18-1.21 on the FEROS velocities (orbit-model dependent); no single adopted value. The range is uncalibrated; a 10% change in the giant mass, not refitted at our distance, moves it by 5%. Version 1 quoted 1.27 +- 0.02 from Gaia alone."
- label: Astrometry alone
  value: "a0 = 0.255 +- 0.020 mas; with the noise refitted, 2 Delta ln L = 143 for a circular orbit (76 with errors shared within a visit; none of 2000 residual shuffles or visit sign flips reaches it). For a dark companion the astrometry alone gives 1.32 (+0.20, -0.17) solar masses, which depends on the parallax zero-point; predicted over measured velocity amplitude 1.06-1.14. The astrometry does not measure the eccentricity."
- label: Inclination
  value: "86.6 (+2.4, -3.7) deg from the shape of the sky orbit alone, above 80.0 deg at 95% credibility (chains ten times longer); 71.5-72.3 deg in the variant with free scan-angle harmonics. The 55-70 deg of Hinkle et al. (2024) is disfavoured (P(i < 70 deg) < 0.01, or 0.03-0.05 in that variant), not excluded as version 1 said."
- label: Eclipse
  value: "At the bias-corrected parallax, about 16.7 d per orbit (15.1-17.3 d over variants; version 1: 15.9 d). Predicted mid-eclipse 2027 March 18.0 and 2027 September 26.6 UT (+-0.3 d statistical; the two published ephemerides differ by about 1 d). The one Swift non-detection, after the source had faded into a low state, is only a candidate eclipse."
- label: Withdrawn
  value: "'Every combination lies below the Chandrasekhar mass ... a light neutron star' (version 1). The mass is consistent with the neutron star that the X-ray spectrum indicates; dynamically, a massive white dwarf is not excluded."
---

## Findings
- **What changed since the entry above.** The mass is a range, 1.17-1.27 solar masses for a 0.99 solar-mass giant, over the three velocity-amplitude scales, not 1.27 +- 0.02 from Gaia alone; the robust difference is between the amplitudes of Gaia and Hinkle et al. (5%, 4.7-5.0 sigma), and the FEROS amplitude depends on the orbit model (25.9 km/s eccentric, 26.3 circular). The compact-object mass is within 2.2% of its spectroscopic minimum (95%, Gaia-only joint fit).
- **Corrections.** The 95% inclination limit is 80.0 deg (71.5-72.3 deg with free scan-angle harmonics), not "above 72.0 deg in every fit"; the detection is now a likelihood ratio with the noise refitted, 2 Delta ln L = 143 (the entry above quotes Delta chi2 = 485 and a 0.248 mas orbit; version 2 gives a0 = 0.255 +- 0.020 mas); the eclipse lasts about 16.7 d, not 15.9 d, and the first predicted mid-eclipse is 2027 March 18.0, not March 17. With the measured line widths the giant fills 0.93 +- 0.06 (Hinkle et al.) or 0.99 +- 0.12 (Nagarajan et al.) of its Roche lobe; only the photometric radius (0.76) puts it clearly inside, so the earlier 0.76-0.82 is replaced.
- **Swift.** The non-detection near predicted egress is a candidate eclipse only: the source was already fading into a low state, and its eclipse probability at the end of the pointing is 0.58 on our ephemeris and 0.39 on that of Nagarajan et al.
- **Added.** Why Gaia DR4 published no astrometric orbit for the star (its image-shape statistic fails the DR4 acceptance criterion for P < 1 yr), the DR4 scan-angle diagnostics, tests of the 63 d scan-law alias and of a second velocity harmonic, and credits to the Gaia DR4 catalogue mass row, the Skydex entry of J. West-Roberts and El-Badry et al. (2024a,b).
