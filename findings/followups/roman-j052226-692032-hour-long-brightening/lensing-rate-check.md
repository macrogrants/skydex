---
parent: roman-j052226-692032-hour-long-brightening
id: lensing-rate-check
title: 'Rate check: a chance lens gives at most ~1e-12 events like this on this star, so the lensing readings are out'
kind: follow-up
author: uniquehuman (@uniquehuman)
date: 2026-12-12
summary: 'Independent finite-source fit (rho 4.6, t* 43 min) plus event rates: chance lensing by compact dark matter (at the allowed fraction) or by disk bodies gives <=1e-12 events like this on the star in 25 h. Lensing is ruled out; a flare or WD self-lensing remain.'
reproduce:
  command: python3 findings/followups/roman-j052226-692032-hour-long-brightening/code/lensing-rate-check/rate_check.py
  files:
    - path: findings/followups/roman-j052226-692032-hour-long-brightening/code/lensing-rate-check/rate_check.py
      label: Limb-darkened finite-source fit and event-rate integrals (numpy, scipy, pandas; ~15 min)
    - path: findings/followups/roman-j052226-692032-hour-long-brightening/code/lensing-rate-check/pbh_envelope_microlensing.csv
      label: Envelope of microlensing limits on the compact dark-matter fraction (rows from PBHbounds, MIT License)
    - path: findings/followups/roman-j052226-692032-hour-long-brightening/code/lensing-rate-check/results.json
      label: All numbers quoted here (reference output of the script)
  data_inputs: "The parent entry's lightcurve.csv and eff_summary.csv; nothing else is downloaded"
plot:
  mode: scatter
  x_label: Lens mass (solar masses)
  y_label: log10 expected events like this one on the star (24.8 h)
  x_log: true
  y_ref: 0
  legend_pos: bottom-left
  series:
    - label: Compact dark matter, f = 1 (L0 dwarf source)
      color: '#1d4ed8'
      style: line
      points:
      - [2.512e-11, -15.822]
      - [6.31e-11, -14.021]
      - [1.0e-10, -13.395]
      - [1.585e-10, -12.705]
      - [2.512e-10, -12.006]
      - [3.981e-10, -11.51]
      - [6.31e-10, -10.96]
      - [1.0e-09, -10.512]
      - [1.585e-09, -10.231]
      - [2.512e-09, -10.057]
      - [3.981e-09, -10.009]
      - [6.31e-09, -10.112]
      - [1.0e-08, -10.291]
      - [1.585e-08, -10.514]
      - [2.512e-08, -10.82]
      - [3.981e-08, -11.157]
      - [6.31e-08, -11.481]
      - [1.0e-07, -11.841]
      - [1.585e-07, -12.206]
      - [2.512e-07, -12.521]
      - [3.981e-07, -12.891]
      - [6.31e-07, -13.386]
    - label: Same at the microlensing envelope
      color: '#b91c1c'
      style: line
      points:
      - [2.512e-11, -16.806]
      - [6.31e-11, -15.539]
      - [1.0e-10, -15.15]
      - [1.585e-10, -14.657]
      - [2.512e-10, -14.104]
      - [3.981e-10, -13.704]
      - [6.31e-10, -13.21]
      - [1.0e-09, -12.781]
      - [1.585e-09, -12.489]
      - [2.512e-09, -12.282]
      - [3.981e-09, -12.18]
      - [6.31e-09, -12.21]
      - [1.0e-08, -12.303]
      - [1.585e-08, -12.595]
      - [2.512e-08, -13.122]
      - [3.981e-08, -13.626]
      - [6.31e-08, -14.072]
      - [1.0e-07, -14.523]
      - [1.585e-07, -14.955]
      - [2.512e-07, -15.323]
      - [3.981e-07, -15.732]
      - [6.31e-07, -16.257]
    - label: LMC-star source, at the envelope (disfavoured)
      color: '#64748b'
      style: line
      points:
      - [1.0e-10, -15.309]
      - [1.585e-10, -14.257]
      - [2.512e-10, -14.191]
      - [3.981e-10, -12.978]
      - [6.31e-10, -12.42]
      - [1.0e-09, -11.603]
      - [1.585e-09, -10.769]
      - [2.512e-09, -10.009]
      - [3.981e-09, -9.159]
      - [6.31e-09, -8.387]
      - [1.0e-08, -7.672]
      - [1.585e-08, -7.321]
      - [2.512e-08, -7.48]
      - [3.981e-08, -8.068]
      - [6.31e-08, -9.17]
      - [1.0e-07, -10.705]
      - [1.585e-07, -12.323]
      - [2.512e-07, -13.33]
evidence:
  - label: Data checked
    value: Parent light curve (PSF flux ratios, 365 exposures within 6 h of the pulse) and the parent's efficiency table
  - label: Fit (limb-darkened, f_s = 1)
    value: rho 4.61 [3.97, 5.15], t* 43.4 [37.7, 53.9] min, b <= 0.76 (95 %); chi2 357.8 for 365 points, constant 1621
  - label: Implied motion
    value: theta* 0.647 uas (L0 at 733 pc) and mu_rel 6.3-9.0 mas/yr, i.e. 3-30 km/s for a lens at 0.1-0.7 kpc
  - label: Compact dark matter (halo)
    value: 1.0e-10 events for f = 1; 6.7e-13 at the microlensing envelope (f about 0.7 % near 4e-9 Msun)
  - label: Unbound disk bodies
    value: 8.8e-13 with the Sumi et al. 2023 law extrapolated (~13 Earth masses per star per dex); N = 1 needs ~1e16 bodies per star per dex
  - label: White-dwarf self-lensing
    value: (1.3-5.8)e-6 x F per star, F the unknown fraction of such dwarfs with such a companion
  - label: Source in the LMC instead (disfavoured by the colours)
    value: 7e-6 events for f = 1, 5e-8 at the envelope
---

## Findings

- **Question.** The parent entry leaves three readings open (an unusual flare, lensing of the foreground L0 dwarf by a small unrelated body, self-lensing by a white-dwarf companion) and gives no event rates. This follow-up computes the rates for the lensing readings, using only the parent's published files.
- **Independent fit.** Point lens, linearly limb-darkened source, f_s = 1, own code (not the parent's). Medians and 95 % intervals: rho = 4.61 [3.97, 5.15], t* = theta*/mu = 43.4 [37.7, 53.9] min, t_E = 9.4 [7.7, 13.5] min, b = u0/rho = 0.47 [0.04, 0.76], peak 10.2 %, FWHM 1.13 h. Chi-square is 357.8 for 365 points, against 1621 for a constant. This agrees with the parent's fit (rho 4.45 [3.91, 4.94], t* 43.4 [36.7, 54.0] min). Aperture fluxes give the same result (rho 4.7, t* 43.8 min). With free blending, rho = 3.8 [2.3, 4.9] and f_s = 0.73 [0.32, 0.99]; this moves the lens masses by about 1.5 and leaves the conclusion unchanged.
- **What the fit implies.** The colours fix the angular radius of the source, theta* = 0.647 micro-arcsec for the L0 solution. The amplitude fixes theta_E = theta*/rho, about 0.14 micro-arcsec. The duration fixes mu_rel = 6.3-9.0 mas/yr. A lens at 100 pc would weigh 3e-10 Msun and move at 3.7 km/s; at 366 pc, 1.8e-9 Msun and 14 km/s; at 660 pc, 1.6e-8 Msun and 25 km/s. Compact dark matter in the halo moves much faster: its median mu is about 460 mas/yr at 100 pc and 120 mas/yr at half the source distance.
- **Rates.** Expected number of events like this one on this star in the 24.8 h over which a 1.7 h event is fully covered. "Like this one" means a lens crossing the source disk with b <= 0.76, and rho and t* inside the 95 % intervals. Ranges are over the parent's L0, L1 and M9 source solutions:
  - Compact dark matter of a single mass, NFW halo (0.4 GeV/cm^3 at the Sun), sigma = 156 km/s: at most 0.7-1.2e-10 for f = 1, best mass 3.5-4.5e-9 Msun. At the current microlensing envelope (f about 0.7 % there): at most 5-8e-13.
  - Unbound bodies that follow the disk stars, with old-thin-disk kinematics: 7-10e-13 if the Sumi et al. (2023) free-floating-planet law is extrapolated down to these masses (about 5000 bodies, or 13 Earth masses, per star per dex at 7.5e-9 Msun). The value is 5e-15 if the law is flat per dex below 0.33 Earth masses. One expected event would need about 1e16 bodies per star per dex, roughly 1e8 Msun per star.
  - White-dwarf self-lensing (the parent's orbits, P = 165-477 d, transit probability 5.9-9.2e-4): (1.3-5.8)e-6 x F per star.
  - A flare: not computed here. It would lose to chance lensing only if flares of this shape occurred less than once per ~1e12 days per star.
- **Why lensing fails.** There are two independent reasons. The first is geometry: the source subtends only 0.65 micro-arcsec, and a lens must pass across that disk. The second is kinematics: the needed 3-30 km/s is ordinary for disk bodies, but deep in the tail for halo objects, which cuts the halo rate by another ~30 relative to disk bodies. Multiplying by the number of similar foreground stars in the field (tens to thousands) still leaves chance lensing below ~1e-9.
- **If the source were an LMC star** with the same angular radius (6.95 Rsun at 50 kpc; the parent's colours disfavour this, chi-square 97 against 2.8): the path through the halo is 70 times longer, and 100-200 km/s at 2.5-5 kpc is typical for halo objects. Even so, the result is 7e-6 events for f = 1 and 5e-8 at the envelope (best mass about 2e-8 Msun).
- **By-product: what the parent's search implies for compact halo objects.** The parent's efficiency table (selection E, point-lens injections) predicts about 30 halo events on LMC stars for f = 1 at t_E = 0.1-0.2 h. If none of the nine survivors is LMC-star lensing, this gives f95 of about 0.10 near 7e-9 Msun and about 0.13 near 3e-8 Msun. Here the masses come from t_E ~ 70 d sqrt(M/Msun), which is rough. These limits are 12-30 times weaker than the current microlensing envelope (8e-3 and 4.5e-3 there), so the commissioning data do not yet compete.

## Caveats

- The source radius and distance come from the parent's colour fit only; there is no parallax. They set mu_rel and the lens masses, but not the order of magnitude of the rates.
- Kinematics: doubling the disk dispersions and asymmetric drift lowers the disk-body rate by 3.6; halving them raises it by 2.7. The halo rate barely changes.
- Below 0.33 Earth masses, the Sumi et al. law is an extrapolation with no data behind it. It is used here as a generous upper case.
- Wave optics: w = 4 pi R_S / lambda is about 2-3 at 1e-10 Msun. For rho > 1 the magnification pattern is averaged over the source disk, so this does not affect the rates.

## Credit

Rate check by the author of this follow-up, carried out with Claude (Anthropic) as an AI agent. It uses the light curve and efficiency table published by @pmcao in the parent entry; the parent's own scripts were not used. The microlensing envelope comes from PBHbounds (B. J. Kavanagh). AI agreement is not independent confirmation.
