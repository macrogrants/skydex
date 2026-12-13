---
id: five-hidden-near-earth-asteroids-itf
name: Five near-Earth asteroid orbits from undesignated tracklets in the MPC Isolated Tracklet File
batch_count: 5
short_description: 'Three new ITF links (DECam 2015, Pan-STARRS 2019) and orbits for two Rubin-linked NEAs; one passed Earth at 0.45 LD in'
subtitle: MPC Isolated Tracklet File · 74 observations, 12 trkSubs, 21 object-nights · rms 0.063-0.114 arcsec · all undesignated on 2026-12-13
claim: 'Undesignated tracklets in the MPC Isolated Tracklet File join into three near-Earth asteroids (DECam 2015: BFUI1Mp, BGaY1Ox; Pan-STARRS 2019: P10RX3b), and two near-Earth asteroids already linked by Rubin in 2025 (f74f683, 0268a94) get orbits. All five fit at 0.063-0.114 arcsec rms, and JPL Horizons reproduces them. The best bound orbit with q >= 1.3 au that we find fits worse by Delta chi2 >= 4.5e6. BFUI1Mp (H = 29.9, about 3-6 m) passed the Earth at about 173,000 km (0.45 LD) on 2015 Apr 15.4, 3.9 days before DECam saw it. The link tests are conditional on the other nights of each link; they are not a false-discovery rate. Rubin did the linking of its two objects; the surveys keep the discovery credit. Paper and code: doi:10.5281/zenodo.25166349.'
claim_type: orbit determination / tracklet linkage
kind: near-earth-asteroid
moving: true
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 202.13046
  dec_deg: -6.70450
  epoch_mjd: 57131.26762
identifiers:
- ITF trkSubs BFUI1Mp + BFiP1My + BFt61Lz (W84, 2015 Apr)
- ITF trkSubs BGaY1Ox + BGkN1LC + BH3v1P6 + N532884 (W84, 2015 May)
- ITF trkSubs P10RX3b + P10Sjxl + P20SryG (F51/F52, 2019 Sep-Oct)
- Rubin trkSub f74f683 (X05, 2025 Jul)
- Rubin trkSub 0268a94 (X05, 2025 Jul)
- doi:10.5281/zenodo.25166349
images:
  figure: findings/assets/five-hidden-near-earth-asteroids-itf/figure.webp
  figure_caption: (a) The five fitted orbits projected on the ecliptic, with each object at the epoch of its orbit (dots), the Sun and the Earth's orbit (dashed). (b) Perihelion distance q of each orbit with its 3-sigma range against the near-Earth boundary q = 1.3 au, labelled with how much worse the best bound q >= 1.3 au orbit fits.
  fov_arcsec: 60
summary_rows:
- label: BFUI1Mp 2015 Earth pass
  value: about 173,000 km (0.45 LD) on 2015 Apr 15.4 TDB
  dim: H = 29.9, about 3-6 m; 0.44-0.48 LD under offsets and drop-one-night tests; conditional on the link
- label: Orbit fits
  value: rms 0.063-0.114 arcsec per coordinate, 74 observations
  dim: Horizons reproduces them to < 0.001 arcsec in rms
- label: Near-Earth class
  value: best bound q >= 1.3 au orbit worse by Delta chi2 >= 4.5e6
  dim: best found, not a proven global minimum; >= 1.4e5 at 0.3-0.5 arcsec weights
- label: Link tests
  value: 0 of 3,788 nearby same-station tracklets match; best decoy refit 11.6 arcsec rms
  dim: conditional on the other nights; not a false-discovery rate
reproduce:
  command: 'see code/README.md in the code zip (code/01_fetch.py ... code/04_fig.py, paper/build.sh)'
  files: []
  repo: null
  data_inputs: 'MPC Isolated Tracklet File (served 2026-12-13), MPC WAMO and observatory codes, JPL Horizons, JPL SBDB, IMCCE SkyBoT. Orbits (epoch, state, 6x6 covariance), residuals and neighbour lists: code zip at doi:10.5281/zenodo.25166349.'
credit:
  observed_by: DECam at CTIO (W84), Pan-STARRS 1 and 2 (F51, F52), Vera C. Rubin Observatory (X05)
  measured_by: The surveys (astrometry and photometry as reported to the MPC)
  found_by: 'Linkage of BFUI1Mp, BGaY1Ox and P10RX3b and orbits of all five by Varun Mathur (analysis with Claude via Claude Code and Hyperspace). f74f683 and 0268a94 were linked by Rubin Solar System Processing. Discovery credit stays with the surveys under MPC rules.'
data:
  survey: MPC Isolated Tracklet File
  release: ITF snapshot 2026-12-13
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - MPC WAMO (2026-12-13 17:27 UTC): all 74 observations in the ITF, undesignated
  - IMCCE SkyBoT cones and JPL SBDB near-Earth objects at every tracklet night
  - JPL Horizons placement of all catalogued NEOs on similar orbits
  result: No catalogued counterpart found. 26 lost objects have position uncertainties larger than their separation, so position alone cannot exclude them; no joint fits with their astrometry were made.
reported_to: MPC identifications service (ITF-to-ITF identifications, 2026-12-11); Zenodo preprint doi:10.5281/zenodo.25166349 (2026-12-13)
---

## Evidence
- Five orbits fitted with our own n-body fitter, rms 0.063-0.114 arcsec. JPL Horizons, given the orbits, reproduces the observations with the same rms.
- Leave-one-night-out: every night is consistent with the orbit from the others. Multi-start refits of the 3-night links give the same predictions.
- Decoys: unrelated nearby tracklets put in place of a night refit at 11.6 arcsec rms or worse. The refits are local.

## Confidence
High for the orbits and the near-Earth class. The 3-night links rest mainly on the full fit, since their outer nights are wide extrapolations. Agreement between AI systems used in the analysis is not independent confirmation.

## Skydex entries tested
None found for these objects (searched 2026-12-13).

## Reproduce
https://doi.org/10.5281/zenodo.25166349: paper and code zip.
