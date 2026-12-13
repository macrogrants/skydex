---
id: quasar-varstrometry-gaia-dr4
name: Flux-coupled photocentre offsets in 645 Gaia DR4 quasars
batch_count: 645
short_description: Gaia DR4 quasar photocentres move with brightness, mostly in resolved quasars; none needs a second black hole
subtitle: Measurement · Gaia DR4 per-transit astrometry and photometry · 645 quasars, 50 ordinary quasars, 56 radio AGN with VLBI positions
claim: 'In Gaia DR4 per-transit astrometry of 645 quasars, 40 show a photocentre that moves along a sky-fixed vector as the quasar brightens and fades (p <= 0.01; 6.5 expected), and 19 pass a nominal 5% false-discovery rate. The excess is in resolved quasars: 31 of 377 extended ones against 3 of 147 point-like ones and 0 of 50 ordinary quasars. 7 of 56 radio AGN are detected along their Gaia-VLBI offsets (angle test p = 3e-4). Individual detections depend on the model; only Gaia DR4 4743877282074854400, a resolved galaxy, passes every test. No offset requires a second black hole; bound sub-parsec binaries lie below the method''s reach. Paper and code: doi:10.5281/zenodo.25165665.'
claim_type: measurement (population)
kind: other
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 32.564336
  dec_deg: -53.772218
identifiers:
- Gaia DR4 4743877282074854400 (the only quasar significant in every test)
- doi:10.5281/zenodo.25165665
images:
  figure: findings/assets/quasar-varstrometry-gaia-dr4/figure.webp
  figure_caption: '(a) Null-calibrated p-values of the flux-coupled offset for the 645 target quasars (blue), 50 ordinary quasars (green) and 56 radio AGN with VLBI positions (orange); solid line, no signal; dashed, the 5% false-discovery threshold. (b) Offset |D| against G magnitude: 95% upper limits for quasars without a significant offset, significant offsets (squares, diamonds), and radio AGN with their Gaia-VLBI offsets (bars).'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Excess of flux-coupled offsets
  value: 40 at p <= 0.01 against 6.5 expected; 19 at a nominal 5% false-discovery rate
  dim: survives a simpler nuisance model, a position-resampling null and a scan-angle correction (34 at p <= 0.01)
- label: Resolved vs point-like quasars
  value: 31 of 377 extended at p <= 0.01 (3.8 expected); 3 of 147 point-like (1.5 expected)
  dim: 0 of 50 ordinary quasars; host light and an offset nucleus give the same signal
- label: Radio AGN check
  value: 7 of 56 detected, offsets along the Gaia-VLBI direction (median 11 deg, p = 3e-4)
  dim: over the whole radio set the non-detections are in formal tension with a variable core plus constant light
- label: Limits
  value: median 95% limit 17.2 mas on |D| for 626 quasars (rho f_c <~ 142 pc at z = 1)
  dim: no offset requires a second black hole
reproduce:
  command: 'bash paper/build.sh  # numbers, table and figure from the included fit results; code/fit.py reruns the fits (about 10 CPU-minutes per model)'
  files: []
---

Gaia DR4 publishes every transit position of a source together with its simultaneous photometry. If a quasar's variable light is displaced from constant light (a host galaxy, a companion or a second nucleus), the photocentre moves along a fixed direction on the sky as the quasar brightens and fades. We measured this flux-coupled offset for 645 quasars with per-source simulated nulls and false-discovery control. The excess of offsets is real at the population level and lies in resolved quasars. Individual detections depend on the nuisance model, and one large offset (123 mas) turned out to be a scan-angle artefact. No offset requires a second black hole.
