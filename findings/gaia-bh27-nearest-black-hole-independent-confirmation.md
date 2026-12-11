---
id: gaia-bh27-nearest-black-hole-independent-confirmation
name: 'Gaia BH27: the nearest known black hole, independently confirmed'
short_description: The nearest known black hole, 425 light-years away, independently confirmed from public data
subtitle: White dwarf + unseen 9.2 solar-mass companion · 16.9-yr orbit · 130 pc · 25 years of archival positions on one orbit
claim: 'Gaia BH27, reported by El-Badry (2026), is independently confirmed from public survey data alone: Gaia DR4 epoch astrometry and ZTF spin timing give a 9.19 (+0.53/-0.49) solar-mass dark companion at 130.4 +- 1.1 pc, and with no timing at all, self-calibrated SDSS, Pan-STARRS1, DECam and ZTF positions (2000-2025) trace the same orbit and require more than 6.3 solar masses at 3 sigma: too heavy to be anything but a black hole.'
claim_type: independent confirmation of a reported discovery
kind: black-hole
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 264.28527987
  dec_deg: 24.33983412
  epoch_mjd: 57388.0
identifiers:
- Gaia BH27
- Gaia DR4 4557629495620225792
- doi:10.5281/zenodo.25084091
images:
  figure: findings/assets/gaia-bh27-nearest-black-hole-independent-confirmation/figure.webp
  figure_caption: 'Gaia BH27''s north-south wobble, 2010-2026: Pan-STARRS1 (circles) and ZTF (squares) seasonal positions and Gaia DR4 fall on one orbit (curve).'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: companion mass
  value: 9.19 +0.53/-0.49 M☉
  dim: 'Gaia astrometry + ZTF timing, steady spin (published: 8.88 ± 0.26)'
- label: timing-free mass
  value: '> 6.3 M☉ at 3σ'
  dim: archival astrometry only, no spin assumption, without SDSS
- label: distance
  value: 130.4 ± 1.1 pc (425 ly)
  dim: orbital parallax 7.667 mas
- label: orbit
  value: P = 6162 +124/-119 d · e = 0.154
  dim: i = 52.8°
- label: out-of-sample test
  value: DECam χ² = 28.8 / 26
  dim: unfitted 2016-2024 positions; single star χ² = 1,614
- label: white dwarf
  value: 1.17-1.21 M☉, 1301.6-s spin
  dim: Gaia photometry + orbital parallax; DESI spectrum
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and photometry (ESA Gaia archive, DataLink); ZTF light curves and positions (IRSA); Pan-STARRS1 detections (MAST); DECam images (NOIRLab Astro Data Archive); SDSS; DESI. Full method, query recipes and numbers: doi:10.5281/zenodo.25084091.'
credit:
  observed_by: ESA Gaia (DPAC); ZTF; Pan-STARRS1; DECam (NOIRLab); SDSS; DESI
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: Discovered by Kareem El-Badry (2026), who measured the orbit by timing the white dwarf spin with two clocks (ZTF and Gaia photometry). Independent re-analysis, archival-astrometry calibration, timing-free mass and white-dwarf mass by Varun Mathur, using no numbers from the discovery work.
data:
  survey: Gaia DR4 + archival ground astrometry
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - El-Badry 2026, arXiv:2612.05617 (discovery; v1 withdrawn by the author)
  - Gaia DR4 NSS catalogues (not listed)
  - Kilic et al. 2026, arXiv:2612.07721 (refers to BH27 as a known warm DQ + black hole system)
  - Skydex gaia-dr4-30-accelerating-wd-binaries-250pc (N. Andrews, 2026-12-10; lists this source as an accelerating white dwarf, no orbit or mass)
  - arXiv, Zenodo and Skydex searches for independent analyses
  result: Reported by El-Badry (2026); that preprint is currently withdrawn. Kilic et al. (2026) refer to it as a known black-hole system. The Skydex census by N. Andrews (2026-12-10) independently lists the source as an accelerating white dwarf, without an orbit, mass or black-hole identification. BH27 is not in the Gaia DR4 NSS catalogues. No other public independent analysis was found as of 2026-12-11. This entry is an independent confirmation, not a discovery claim.
reported_to: Zenodo preprint doi:10.5281/zenodo.25084091 (2026-12-11).
---

## Evidence
- Gaia DR4 epoch astrometry (114 transits) and the light-travel delay of the white dwarf's 1301.6-s spin in 1,442 ZTF g epochs fit one orbit: P = 6162 (+124/-119) d, e = 0.154, i = 52.8 deg, orbital parallax 7.667 mas (130.4 +- 1.1 pc).
- Archival positions calibrated exposure by exposure on Gaia DR3 stars follow the same orbit: Pan-STARRS1 2010-2014 (chi2 = 11.6 for 10 values vs 103.8 for a single star), ZTF 2018-2025 (5.3 for 18 vs 1,487), SDSS 2000-2001 (within 25 mas; a single star misses by about 0.57 arcsec).
- Out of sample: 13 DECam nights (2016-2024) never used in the fit match the orbit with no fitted offset (chi2 = 28.8 for 26 values, p = 0.32, vs 1,614 for a single star); the four 2024 nights, where a single star misses by 219-265 mas, decide it.
- Gaia's own epoch photometry, not in the fit, recovers the light-travel delay (scale factor f = 0.93, half-maximum 0.82-1.15).

## Measured
- M2 = 9.19 (+0.53/-0.49) Msun with Gaia astrometry + ZTF timing and a steady spin (M1 = 1.0-1.3 Msun); 95%: 8.2-10.2.
- Timing-free, astrometry only and without the SDSS epochs: M2 = 8.9 (+1.3/-0.9) Msun (posterior), profile likelihood 8.3 (+1.0/-0.8), and M2 > 6.3 Msun at 3 sigma (> 5.6 for a 0.5-Msun white dwarf).
- White-dwarf mass 1.17 +- 0.03 (H) / 1.21 +- 0.04 (He) Msun from Gaia photometry and the orbital parallax.

## Inferred
- An unseen companion above 6 Msun cannot be a neutron star, a pair of neutron stars or white dwarfs, or a luminous star (which would outshine the white dwarf by about 12 mag): it is a black hole, the nearest known.

## Confidence
Confirmed independently on the existing public data. Comparison with the discovery orbit: masses agree; our period is 1.8 sigma longer than the published 5945 +- 28 d (2.5 sigma when all ground astrometry is combined). The analysis uses the same Gaia and ZTF data as the discovery work, so it cannot rule out a problem common to those data. Timing alone cannot exclude an arbitrary smooth spin history; the timing-free astrometric route closes that gap. AI agreement is not independent confirmation.

## Left out
Two Pan-STARRS1 detections more than 0.6 arcsec from their season's median, and three rejected DECam exposures (stated in the paper).

## Open questions
- Gaia DR5 epoch astrometry (full 10.5-yr baseline).
- Radial velocities of the white dwarf; the period difference from the discovery orbit.

## Reproduce
Full method, query recipes and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25084091.

## Corrections
