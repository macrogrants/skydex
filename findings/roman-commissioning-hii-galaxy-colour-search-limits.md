---
id: roman-commissioning-hii-galaxy-colour-search-limits
name: "Roman commissioning fields: HII-galaxy colour-candidate search and its limits"
short_description: "HII-galaxy colour kink box in 1062/1084: no excess over shuffled/mirror controls; limits only"
claim: "A catalogue colour search for HII-galaxy candidates in Roman 1062 (EDFS, six filters) and 1084 (PFAC, five filters) finds no population in excess of controls. The frozen box (written 2026-12-13 before any real colour count) requires detection at S/N at least 5 every filter (8 in F158/F184), F158 AB 19.0-25.5, compact-extended shapes, repeat and neighbour cuts, a continuum guard (F106-F184 at most 0.60, F087-F184 at most 0.80), and a single-band line-boost kink (neighbour-interpolated excess at least 0.20 mag at 3 sigma, or blue-edge reversal), motivated by synthetic HII spectra boosting one Roman band by 0.3-0.5 mag. Final counts (1062 real=8197 shuffle=47397.5+-175.7 mirror=2285 shifted=15924 pointtier=94 nearmiss=15542; 1084 real=2449 shuffle=25134.8+-100.2 mirror=987 shifted=6626 pointtier=1784 nearmiss=3856) are far below colour-shuffled controls in both fields; absorption-mirror and shifted-guard controls show ordinary continuum curvature and breaks dominate the box. Broadband colours cannot separate HII galaxies from continuum starbursts, AGN, planetary nebulae, hot stars or red-break galaxies; no redshift or class is claimed. PR726 control: 18 of 18 in 1084 sample within 1.5 arcsec; colour H4H5 pass 1; full primary pass 0. Pixel P1-P5 automated on frozen cap 20/prog: pass 9 of 40. No visual claim. No new population is claimed; this is a scoped limit on this colour box."
claim_type: null-result
status: candidate
kind: hii-galaxy-colour-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-hii-galaxy-colour-search-limits/fig_funnel.webp
    label: "Final-cut counts per program: real primary vs shuffled mean, absorption mirror, shifted guard, point tier, near-miss (log scale)"
  - src: findings/assets/roman-commissioning-hii-galaxy-colour-search-limits/fig_pointtier.webp
    label: "H5 passers by F158 magnitude: primary compact-extended vs point-like stellar-locus tier (log scale)"
  crosshair: false
  survey: auto
  blink_surveys: []
  figure: findings/assets/roman-commissioning-hii-galaxy-colour-search-limits/fig_funnel.webp
  figure_caption: "Frozen HII-galaxy colour-kink box final counts vs controls in 1062 and 1084 (log scale). Real is below shuffled in both fields."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: "Searched (stacked sources)"
  value: "2,503,208 (1062), 5,054,785 (1084)"
  dim: "L3 sky-cell L4 catalogues linked across filters/visits (muse_bluecompact stacked samples, read-only); 100 px from cell edges; aper02 EE-corrected"
- label: "Frozen box"
  value: "kink excess at least 0.20 mag (3 sigma) or blue-edge reversal, plus continuum guard"
  dim: "guard F106-F184 at most 0.60 and F087-F184 at most 0.80; S/N at least 5 every filter (8 in F158/F184), F158 19.0-25.5, compact-extended, neighbour cuts; rules frozen 2026-12-13 before real counts"
- label: "Real vs controls at final cut"
  value: "1062 real=8197 shuffle=47397.5+-175.7 mirror=2285 shifted=15924 pointtier=94 nearmiss=15542; 1084 real=2449 shuffle=25134.8+-100.2 mirror=987 shifted=6626 pointtier=1784 nearmiss=3856"
  dim: "shuffle x10 per cell; absorption mirror excess at most -0.20; shifted guard +0.50 mag; near-miss 0.15 internal only"
- label: "Positive control (PR726 grism)"
  value: "PR726 control: 18 of 18 in 1084 sample within 1.5 arcsec; colour H4H5 pass 1; full primary pass 0."
  dim: "18 PR726 spectroscopic candidates (1088 grism, read-only) matched within 1.5 arcsec to 1084 sample"
- label: "Pixel verification"
  value: "Pixel P1-P5 automated on frozen cap 20/prog: pass 9 of 40. No visual claim."
  dim: "automated L3 growth, centroid, spike, neighbour and presence tests P1-P5 on frozen cap 20/prog by kink sigma; no visual classification claimed"
- label: "Known-object dispositions"
  value: "Known dispositions for 9 rows in tables.txt (SIMBAD/NED cones, Skydex match, PR726 cross-match)."
  dim: "SIMBAD and NED 10-arcsec cones with must-return controls, Skydex match.py (no rebuild), PR726 cross-match within 5 arcsec; log in tables"
- label: "Point-like tier"
  value: "per-magnitude counts in tables.txt and fig_pointtier"
  dim: "colour-passing point-like sources are the stellar-locus contamination estimate (hot stars, PNe, compact HII regions), never promoted"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Roman Space Telescope WFI commissioning programs 1062 and 1084 (public archive); PR726 grism positions from program 1088 read-only"
reproduce:
  command: sh findings/code/roman-commissioning-hii-galaxy-colour-search-limits/run_all.sh
  files:
  - path: findings/code/roman-commissioning-hii-galaxy-colour-search-limits/tables.txt
    label: "Bundled funnel, controls, point-tier, positive control, pixel cap verdicts, known dispositions, theory and calibration tables"
  - path: findings/code/roman-commissioning-hii-galaxy-colour-search-limits/RULES.md
    label: "Frozen dated rules, theory justification, degeneracy statement and controls"
evidence: |
  Boundary: PR726 is spectroscopic (1088 grism); this is a catalogue colour-kink search in 1062/1084 imaging and claims no line, redshift or class. muse_bluecompact PR845 searched monotonic blue continuum; this box requires a kink or reversal (overlap flagged in tables).
  Theory: synthetic HII spectra (00_theory.py) boost one Roman band by 0.33-0.53 mag where H-alpha or [OIII] lands in it; interpolated excesses are typically 0.12-0.39 mag in those windows, motivating the 0.20 threshold and stated incompleteness.
  Degeneracy: AGN lines, continuum starbursts, planetary nebulae and compact HII regions (point tier), hot stars, and Balmer-break galaxies can all produce a kink; mirror and shifted controls measure the break population.
  Pixel cap: thousands of passers exceed the frozen cap of 20 per program ranked by kink sigma; the cap is a morphology check on the extreme tail only and cannot rescue a population claim below shuffled controls.
  Latent: sources are stacked multi-visit; distinct-date counts are in pixel tables. No claim rests on a single date in this limits framing.
  Not checked: forced photometry, spectroscopy, dedicated HII catalogues beyond SIMBAD cones (attempted and logged), injection completeness for real HII galaxies, human visual classification, programs beyond 1062/1084.
---
