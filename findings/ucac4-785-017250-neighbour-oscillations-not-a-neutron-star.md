---
id: ucac4-785-017250-neighbour-oscillations-not-a-neutron-star
name: 'A neighbour''s oscillations faked a neutron star candidate in UCAC4 785-017250'
short_description: The TESS oscillations listed for this giant belong to a brighter star 32 arcsec away; its companion weighs 1.23 Suns
subtitle: K giant at 1.45 kpc · Gaia DR4 6.0-yr astrometric + spectroscopic orbit refit · TESS pixel test puts the catalogue numax on TIC 396796488
claim: 'The asteroseismic numax = 36.3 +- 3.7 uHz that Hon et al. (2021) list for the red giant UCAC4 785-017250 (Gaia DR4 1104380093466166912) belongs to the giant TIC 396796488, 32 arcsec away and 1.6 mag brighter in the TESS band: a regression of the TESS image pixels on the target''s public light curve puts 3 +- 3% of the band-limited variable flux on the target. Combined with the Gaia DR4 orbit at that orbit''s distance (1.45 kpc), the catalogue numax would have made the giant 1.91 +- 0.22 Msun and the companion 1.60 +- 0.11 Msun, a neutron-star candidate that neither catalogue proposed. Our refit of the DR4 epoch data reproduces the orbit (P = 5.98 +- 0.10 yr, e = 0.469, a0 = 1.576 mas, K = 9.05 +- 0.14 km/s); with the host mass from the star''s own luminosity, 1.12 (+0.27, -0.17) Msun, the companion is 1.23 (+0.15, -0.10) Msun (3-sigma floor 1.15 Msun at that host mass): an ultramassive white dwarf, a light neutron star or a close pair of faint dwarfs, with a coeval normal star strongly disfavoured. Paper and code: doi:10.5281/zenodo.25165339.'
claim_type: independent test of a catalogue-derived neutron-star reading (refutation, with the mechanism)
kind: refuted-neutron-star-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 98.24975357
  dec_deg: 66.87463406
identifiers:
- UCAC4 785-017250 = TIC 396796493 = Gaia DR4 1104380093466166912
- neighbour TIC 396796488 = Gaia DR3 1104380063402214144
- doi:10.5281/zenodo.25165339
images:
  figure: findings/assets/ucac4-785-017250-neighbour-oscillations-not-a-neutron-star/figure.webp
  figure_caption: '(a) TESS sector-60 power spectra of the public QLP light curve of UCAC4 785-017250 (blue), of the neighbour TIC 396796488 scaled by the fitted slope squared (orange, dashed), and of the target after the scaled neighbour is subtracted (green); grey: the catalogue numax. (b) Companion mass against host mass from our fit of the Gaia DR4 orbit (line: best value; grey: 3-sigma range at fixed host mass); orange: host mass from the catalogue numax (the neighbour''s signal) at the orbit''s distance; blue: host mass from the star''s own luminosity.'
  fov_arcsec: 90
  survey: auto
summary_rows:
- label: Whose oscillations
  value: 3 +- 3% of the band-limited variable flux is on the target; target-only injections come back at 1.00
  dim: target light curve a scaled copy of the neighbour's (r = 0.97-0.99); TESS-SPOC slope 0.59 +- 0.12 vs 0.59 expected if the neighbour oscillates, >~10 if the target did
- label: Orbit (Gaia DR4 epoch data, refit)
  value: P = 5.98 +- 0.10 yr, e = 0.469 +- 0.012, a0 = 1.576 +- 0.027 mas, K = 9.05 +- 0.14 km/s
  dim: 182 transits, 98 RVS velocities; agrees with the DR4 catalogue orbit; photocentre ratio kappa = 1.00 (dark companion)
- label: The would-be candidate
  value: with the catalogue numax at 1.45 kpc, giant 1.91 +- 0.22 Msun, companion 1.60 +- 0.11 Msun (1.52 with the catalogue's orbit)
  dim: neither catalogue proposed a neutron star; the DR4 mass table has 1.10 Msun for a 1.01 Msun host
- label: Companion without asteroseismology
  value: 1.23 (+0.15, -0.10) Msun for a 1.12 (+0.27, -0.17) Msun host; 3-sigma floor 1.15 Msun at that host mass
  dim: central values 1.1-1.4 Msun across zero-point and mass-function choices; massive white dwarf, light neutron star or close dwarf pair
reproduce:
  command: 'paper/build.sh'
  files: []
  repo: null
---

The TESS asteroseismic catalogue of Hon et al. (2021) lists numax = 36.3 uHz for the red giant UCAC4 785-017250 and 34.0 uHz for a second giant, TIC 396796488, 32 arcsec away. A TESS pixel is 21 arcsec, so the two stars' photometric apertures overlap. Regressing every image pixel on the target's public light curve shows that the oscillation signal sits on the neighbour.

Gaia DR4 publishes a 6-year combined astrometric and spectroscopic orbit for UCAC4 785-017250 and a companion mass of 1.10 Msun. Used at the orbit's distance, the catalogue numax would make the giant nearly twice as heavy and the companion a 1.60 Msun neutron-star candidate. With the star's own luminosity instead, the companion is 1.23 Msun. A catalogue numax should be checked against bright neighbours, and against the distance it assumed, before it is used to weigh a companion.
