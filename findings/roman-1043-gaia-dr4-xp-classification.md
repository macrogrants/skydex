---
id: roman-1043-gaia-dr4-xp-classification
name: 'Gaia DR4 XP classifications of Roman program 1043 bright point sources and their limits'
short_description: 'DR4 XP classes for Roman 1043 bright point sources; 28 pixel-pass HR diagnostics'
claim: 'A dated frozen rule (2026-12-14, before any Gaia matching) defined a bright point-like Roman 1043 sample (mag F158 15-19, median neighbour distance at least 2 arcsec; 8757 rows) and matched it to Gaia DR4 with proper-motion propagation from ref_epoch 2017.5 to Roman epoch 2026.82 (under 2 arcsec; 8730 unique sources, 8730 matched rows). Real versus shifted controls: shift_ra60 matched 429 unique 424 claimed 40 hr_wd 4; shift_dec_60 matched 451 unique 449 claimed 58 hr_wd 1. Frozen XP-proxy classes (unique) WD-like 0, subdwarf-like 1102, giant-like 269, dwarf-like 4406, unclassified 2953. Claimed-unusual unique 1371 (non-overlap 1343); frozen WD-like is as calibrated in the deep fields (GSP-Phot logg cannot reach WD values there). Supplementary strong HR diagnostics (P3, MG at least 10, BP-RP at most 1, xp_ok, RUWE at most 1.4) count 0 in this field, so the capped pixel set is tier (ii): claimed subdwarf-like ranked by parallax S/N; 28 of 30 pass L2 F158 point-source growth, centroid and neighbour checks. All are known Gaia sources; no WD identification, distance or membership is claimed beyond the stated P3 tier.'
claim_type: measurement
status: candidate
kind: gaia-dr4-xp-classification-1043
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1043-gaia-dr4-xp-classification/hr_coverage.png
  figure_caption: 'Left: HR diagram (P3 only) coloured by frozen XP class. Right: AP-XP presence versus G.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1043
- Gaia DR4 gaiadr4.gaia_source plus ap_xp plus ap_class via ESA TAP queried 2026-12-14
summary_rows:
- label: 'Roman sample and matches'
  value: '8757 rows; 8730 unique'
  dim: 'mag F158 15-19 and nn_med at least 2 arcsec from the deepvar parent (read-only cache)'
- label: 'Frozen XP classes (unique)'
  value: 'WD 0 subdwarf 1102 giant 269 dwarf 4406'
  dim: 'Copied exactly from the gaia4xp frozen clauses; GSP-Phot logg limitation stated'
- label: 'Claimed unusual and controls'
  value: '1371 real vs 40/424 / 58/449 shifted unique'
  dim: 'Real claimed rate 0.157; shifted controls measure chance-match class rates'
- label: 'Pixel-verified ranked subdwarf-like'
  value: '28 of 30'
  dim: 'L2 F158 growth/centroid/neighbour checks on the capped ranked set'
reproduce:
  command: sh findings/code/roman-1043-gaia-dr4-xp-classification/run_all.sh
  files:
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/tables.txt
    label: Class counts controls claimed and strong-HR lists pixel verdicts known checks
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/run_all.sh
    label: Sequential gated chain audit sample canary tiles match fetch classify controls dedupe pixel known planted entry
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/RULES.md
    label: Frozen dated rules 2026-12-14 before matching
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/gate.py
    label: Load gate wait at 40 never start at 48
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/taplib.py
    label: Sequential ESA TAP POST client with backoff and generic UA
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/classify_lib.py
    label: Frozen gaia4xp classification clauses adapted to 1043 colours
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/00_audit.py
    label: Dedup audit on disk first
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/00_sample.py
    label: Roman 1043 bright point-like sample from deepvar parent
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/01_canary.py
    label: TAP must-return canaries before matching
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/02_gaia_tiles.py
    label: Tiled Gaia DR4 cone retrieval cached per tile
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/03_match.py
    label: PM-propagated matching to 2026.82 plus shifted controls
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/04_fetch_apxp.py
    label: Sequential AP-XP and AP-class fetch by source_id chunks
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/05_classify.py
    label: Frozen classification and coverage diagnostics
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/06_controls.py
    label: Shifted-control class counts
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/07_dedupe.py
    label: Dedupe against prior Roman lists at 2 arcsec
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/08_pixel.py
    label: L2 F158 pixel verification of ranked subset
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/09_known.py
    label: SIMBAD NED cones and Skydex cones for ranked sets
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/10_planted.py
    label: Planted synthetic rows through classify and match
  - path: findings/code/roman-1043-gaia-dr4-xp-classification/11_figs_entry.py
    label: Figures tables and this entry generator
  data_inputs: 'Roman program 1043 public L4 catalogues via the read-only deepvar parent cache (F062/F158 compact) and L2 F158 public bucket for pixel checks; Gaia DR4 gaiadr4.gaia_source, ap_xp and ap_class via ESA TAP (tiled cones, canary-gated, cached per tile and chunk); SIMBAD Harvard TAP and NED TAP cones for the capped ranked set; Skydex local index via match.py.'
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope program 1043 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 XP classifications of Roman program 1043 bright point sources

## Claim
8730 unique Gaia DR4 sources match the frozen Roman 1043 bright point-like sample
(8757 Roman rows from the deepvar parent; rules frozen 2026-12-14 before any
matching, in the staged RULES.md). Frozen XP-proxy classes (unique): WD-like 0,
subdwarf-like 1102, giant-like 269, dwarf-like 4406,
unclassified 2953. Claimed-unusual unique 1371 (non-overlap 1343);
strong supplementary HR-diagram WD diagnostics (P3, MG at least 10, BP-RP at most 1):
0 before the pixel quality gate. Pixel-verified subset: 28 of 30 checked.
These are known Gaia stars with XP-proxy classes and Roman characterisation, not newly
discovered objects; no distance or membership claim beyond the stated parallax tier
(P3 means parallax S/N at least 3). AP-XP coverage versus G is in the figure.

## Method
AP-XP (gaiadr4.ap_xp) GSP-Phot Teff and logg joined to PM-propagated (ref_epoch 2017.5 to
Roman 2026.82) matches under 2 arcsec; gaia_source retrieved by own tiled cones on ESA TAP
with a must-return canary (bright control source plus 1043-centre cone), sequential requests
with backoff, cached per tile and per AP-XP chunk. Classes copied exactly from the gaia4xp
frozen clauses (also used for the bulge 1054 remainder); supplementary HR flags pre-stated.
Controls: Roman positions shifted +60 arcsec RA and -60 arcsec Dec: shift_ra60 matched 429 unique 424 claimed 40 hr_wd 4; shift_dec_60 matched 451 unique 449 claimed 58 hr_wd 1. The real
claimed-unusual rate is 0.157; shifted chance matches give the comparison in the
figure and tables, and no excess over controls is claimed where the counts do not show one.
Roman colour consistency uses F062-F158 as frozen for 1043. Dedupe against prior 1043 and
deep-field lists at under 2 arcsec (inventory in tables.txt). Skydex cones (match.py,
2 arcsec): claimed_nonoverlap 3 match(es) in 1 finding(s); strongHR_nonoverlap no output file (zero matches or empty set); pixel_pass 1 match(es) in 1 finding(s). SIMBAD and NED 10 arcsec cones (canary-gated, Harvard
TAP primary for SIMBAD) for the pixel-pass plus strong-HR union capped at 60 are tabled;
canary or endpoint failures are recorded as NOT CHECKED there and in known_log.txt.
Pixel checks use L2 F158 growth, centroid and neighbour criteria copied from the bulge
remainder, with the deepvar clustered detection as the position. Planted synthetic cases
(WD-like, giant-like, subdwarf-like, dwarf-like, unclassified, blocked-claimed and a
PM-propagated match) are reported in planted_summary.txt in tables.txt.

## Pixel-verified ranked subdwarf-like objects (known Gaia stars, XP-proxy classes, Roman point-like)
- 2128117541685424128 ra=294.00543 dec=+46.31066 G=15.78 BP-RP=1.38 MG=6.78 plxsn=89.5 F158=15.02
- 2128150561394191744 ra=294.16513 dec=+46.61751 G=15.98 BP-RP=1.47 MG=6.96 plxsn=81.4 F158=15.10
- 2128150458314946432 ra=294.11993 dec=+46.59403 G=15.86 BP-RP=1.33 MG=6.67 plxsn=78.8 F158=15.16
- 2128146953622509568 ra=294.35280 dec=+46.54383 G=15.37 BP-RP=1.08 MG=5.62 plxsn=77.7 F158=15.06
- 2080064279347983104 ra=294.58255 dec=+46.10986 G=15.59 BP-RP=1.16 MG=6.06 plxsn=75.4 F158=15.16
- 2128133759482203520 ra=294.50202 dec=+46.44042 G=15.95 BP-RP=1.53 MG=6.86 plxsn=75.1 F158=15.01
- 2128151832704554240 ra=294.21834 dec=+46.65888 G=15.51 BP-RP=1.12 MG=5.85 plxsn=73.0 F158=15.13
- 2128146163347701760 ra=294.30652 dec=+46.51950 G=15.58 BP-RP=1.10 MG=5.94 plxsn=71.8 F158=15.22
- 2128144617159422208 ra=294.29514 dec=+46.41023 G=15.54 BP-RP=1.12 MG=5.92 plxsn=69.9 F158=15.15
- 2080099463723241728 ra=294.79714 dec=+46.50544 G=15.65 BP-RP=1.22 MG=6.27 plxsn=69.4 F158=15.14
- 2128169321811121664 ra=293.77631 dec=+46.49220 G=15.87 BP-RP=1.33 MG=6.52 plxsn=69.2 F158=15.17
- 2128135992865278464 ra=294.69309 dec=+46.45259 G=15.53 BP-RP=1.03 MG=5.66 plxsn=68.7 F158=15.28
- 2128130460947328000 ra=294.56360 dec=+46.39494 G=15.98 BP-RP=1.37 MG=6.70 plxsn=67.6 F158=15.21
- 2128131800977076352 ra=294.49087 dec=+46.35447 G=15.71 BP-RP=1.19 MG=6.09 plxsn=67.0 F158=15.19
- 2128140975027344384 ra=294.56658 dec=+46.59253 G=15.82 BP-RP=1.21 MG=6.26 plxsn=66.3 F158=15.31
- 2080089190158454784 ra=294.78117 dec=+46.21421 G=15.97 BP-RP=1.25 MG=6.59 plxsn=64.5 F158=15.31
- 2128135958505532672 ra=294.69567 dec=+46.42924 G=15.54 BP-RP=1.01 MG=5.55 plxsn=64.4 F158=15.32
- 2128133106647121408 ra=294.40015 dec=+46.42085 G=15.66 BP-RP=1.04 MG=5.84 plxsn=63.7 F158=15.38
- 2128163686813965568 ra=293.78490 dec=+46.31573 G=15.75 BP-RP=1.13 MG=6.08 plxsn=63.6 F158=15.31
- 2128103763430151808 ra=294.47785 dec=+46.17030 G=15.87 BP-RP=1.18 MG=6.23 plxsn=60.4 F158=15.34
- 2128169253091646336 ra=293.80154 dec=+46.46968 G=16.22 BP-RP=1.47 MG=6.95 plxsn=59.3 F158=15.35
- 2128138260608073216 ra=294.73195 dec=+46.56762 G=16.07 BP-RP=1.46 MG=6.52 plxsn=59.1 F158=15.19
- 2128121871012584320 ra=294.22229 dec=+46.40219 G=16.20 BP-RP=1.48 MG=6.82 plxsn=58.8 F158=15.31
- 2128126475217502208 ra=294.06420 dec=+46.50573 G=16.33 BP-RP=1.49 MG=6.92 plxsn=57.4 F158=15.42
- 2128108844377094528 ra=294.38486 dec=+46.33614 G=15.66 BP-RP=1.12 MG=5.77 plxsn=57.0 F158=15.25
- 2128153859929230720 ra=294.48734 dec=+46.67269 G=16.11 BP-RP=1.39 MG=6.50 plxsn=56.4 F158=15.33
- 2128146369507676288 ra=294.23938 dec=+46.53608 G=15.89 BP-RP=1.16 MG=5.97 plxsn=56.1 F158=15.44
- 2128150973711078656 ra=294.25110 dec=+46.59240 G=16.10 BP-RP=1.22 MG=6.43 plxsn=56.0 F158=15.56
These pass L2 F158 point-source growth, centroid and neighbour checks. They are
subdwarf-like by the frozen XP-proxy clauses with P3 parallaxes, not proven
subdwarfs; GSP-Phot and astrometry caveats are in Limits.

## Figures
![HR diagram and AP-XP coverage](hr_coverage.png)
![Class counts real vs controls](class_counts.png)

## Limits / not checked
Per-source XP coefficient spectra are not in DR4 TAP (not checked). The Roman parent
inherits deepvar catalogue cuts (sharpness, extended flag, psf flags); no additional
per-source sharpness cut was applied here. Frozen WD-like uses GSP-Phot logg, which in
the deep-field calibration sample maxed at 5.43 and cannot reach WD values; frozen WD
counts and supplementary HR diagnostics are both reported per object, and supplementary
HR objects are not proven white dwarfs. The pixel subset is capped and ranked as frozen;
census objects outside it are not individually pixel-claimed. The latent/persistence
predecessor test is inapplicable as frozen because the claim rests on multi-exposure
parent catalogue positions (8 or more dates per parent source), not a single date.
Sources with no AP-XP row (mostly G at least 20) are unclassified by construction.
SIMBAD/NED results are only as tabled for the capped set; anything recorded NOT CHECKED
there was not checked. No report was sent to any outside service beyond read-only TAP cones.

