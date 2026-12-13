---
id: gaia-bh4-self-lensing-times
name: Gaia BH4 self-lensing times (only Gaia DR4 black hole that can line up with its star)
short_description: Of 26 named Gaia DR4 black holes only Gaia BH4 can self-lens; predicted 1370 ppm pulses, TESS ephemeris and 2027 windows
subtitle: Lensing geometry of the Gaia DR4 black-hole orbit table · Gaia BH4 ephemeris, TESS pulse search and 2027 observing windows
claim: 'Of the 26 named black holes in the Gaia DR4 black-hole orbit table, only Gaia BH4 can pass in front of its star closely enough to magnify it appreciably; the other 25 miss by 8 to 4430 times the stellar radius plus Einstein radius. If its orbit is within 5.6 deg of edge-on (probability 0.35 for the archive inclination; 0.10-0.18 for alternatives), the black hole brightens the star by up to 1370 ppm over a 1.4-h disc crossing every 45.1 h. TESS shows no significant pulse; the lensing probability after TESS is 0.20 (0.08-0.31 across full-data models; 0.34 to 0.08 as the TESS dilution goes from 0.47 to 1). Reference ephemeris BJD_TDB = 2461498.064 + 1.8777948 E (2027-04-02 13:25 UTC at Earth), formal error 36-39 min in 2027 (107 min with scaled errors). Paper and code: doi:10.5281/zenodo.25165925.'
claim_type: prediction + archival test (public data)
kind: compact-object-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 199.56075
  dec_deg: -49.64590
identifiers:
- Gaia BH4 = Gaia DR4 6081751760764752640
- TIC 245342563
- doi:10.5281/zenodo.25165925
images:
  figure: findings/assets/gaia-bh4-self-lensing-times/figure.webp
  figure_caption: 'Left: closest sky-projected separation at conjunction against the reach of self-lensing (stellar radius + Einstein radius) for the 26 named Gaia DR4 black holes; only Gaia BH4 reaches the shaded region. Right: TESS residuals of Gaia BH4 around the reference conjunction after removal of the tidal model, with the predicted pulse of a central crossing (solid) and as TESS would record it through the dilution (dashed).'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Self-lensing possible
  value: only Gaia BH4 of 26; the others miss by 8-4430 x (R* + R_E)
  dim: none of 40 000 covariance draws per system comes within R* + R_E
- label: Gaia BH4 pulse
  value: up to 1370 ppm, 1.4-h disc crossing, every 45.1 h; needs i within 5.6 deg of edge-on
  dim: prior 0.35 (archive inclination); 0.18 scaled error; 0.10 refit-implied inclination
- label: TESS (8 sectors)
  value: no significant pulse; lensing probability 0.20 (0.08-0.31 full-data models)
  dim: noise model with a phase-locked systematic, passes a half-period null test; dominated by the TESS dilution
- label: 2027 ephemeris
  value: BJD_TDB 2461498.064 + 1.8777948 E; E = 0 at 2027-04-02 13:25 UTC
  dim: formal 36-39 min; 107 min scaled; 44 observable formal-error windows, 3 scaled (Apr 8, 11, 17)
reproduce:
  command: 'unzip gaia_bh_self_lensing_times_code.zip && cd gaia_bh_self_lensing_times && sh code/run_all.sh'
  files: []
---
