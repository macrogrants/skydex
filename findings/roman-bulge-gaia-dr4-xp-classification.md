---
id: roman-bulge-gaia-dr4-xp-classification
name: 'Gaia DR4 XP classifications of Roman bulge (1054) bright point sources and their limits'
short_description: 'DR4 XP classes for Roman 1054 bright point sources; 21 pixel-pass HR diagnostics'
claim: 'A dated frozen rule (2026-12-13 16:05 UTC, before any Gaia matching) defined a bright point-like Roman 1054 sample (ref_F213 15-19, nn_d>=2 arcsec; 743979 rows) and matched it to Gaia DR4 with proper-motion propagation from ref_epoch 2017.5 to Roman epoch 2026.76 (<2 arcsec; 183273 unique sources, median sep 0.012 arcsec real vs shift_ra60: matched 315588 unique 308317 claimed 61212 hr_wd 412; shift_dec_60: matched 314704 unique 307295 claimed 61223 hr_wd 444). AP-XP coverage is ~100% below G=20 and 0% at G>=20. Frozen gaia4xp XP-proxy classes (unique): {unclassified: 115884, dwarf-like: 48695, giant-like: 12521, subdwarf-like: 6173}; claimed-unusual unique 18691 with NO excess over shifted controls (real claimed rate 10.2% vs ~19.9% shifted, because chance bulge Gaia sources classify giant-like at high rate). Frozen WD-like is 0 (GSP-Phot logg max 5.48 in this sample, as in the deep-field calibration). Supplementary strong HR diagnostics (P3 parallax S/N>=3, MG>=10, BP-RP<=1, xp_ok, RUWE<=1.4) ranked for pixel checks: 21 of 30 pass L2 F213 point-source growth/centroid/neighbour checks and have no Skydex match within 2 arcsec. All are known Gaia sources; no WD identification, distance, or membership is claimed beyond the stated P3 tier.'
claim_type: measurement
status: candidate
kind: bulge-gaia-dr4-xp-classification
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-bulge-gaia-dr4-xp-classification/hr_coverage.png
  figure_caption: 'Left: HR diagram (P3 only) coloured by frozen XP class; grey unclassified cloud at MG 7-22 is dominated by no-APXP faint sources. Right: AP-XP presence vs G.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
- Gaia DR4 gaiadr4.gaia_source plus ap_xp plus ap_class via ESA TAP queried 2026-12-13
summary_rows:
- label: 'Roman sample and matches'
  value: '743979 rows; 183273 unique'
  dim: 'ref_F213 15-19 and nn_d>=2 arcsec from bulge2 tile masters (read-only cache); real matched 184040 rows'
- label: 'Frozen XP classes (unique)'
  value: 'WD 0 subdwarf 6173 giant 12521 dwarf 48695'
  dim: 'Copied exactly from muse_gaia4xp frozen clauses; GSP-Phot logg max 5.48 so WD clauses cannot fire'
- label: 'Claimed unusual and controls'
  value: '18691 real vs 61212/61223 shifted unique'
  dim: 'No excess: shifted chance matches classify giant-like at higher rate in the dense bulge field'
- label: 'Pixel-verified strong HR diagnostics'
  value: '21 of 30'
  dim: 'L2 F213 growth/centroid/neighbour checks; 0 Skydex matches within 2 arcsec for the pass subset'
reproduce:
  command: sh findings/code/roman-bulge-gaia-dr4-xp-classification/run_all.sh
  files:
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/tables.txt
    label: Class counts controls claimed and strong-HR lists pixel verdicts
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/run_all.sh
    label: Sequential chain sample canary union match fetch classify controls dedupe pixel entry
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/RULES.md
    label: Frozen dated rules 2026-12-13 with Amendments A1 retrieval and A2 pixel quality gate
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/taplib.py
    label: Sequential ESA TAP POST client with generic UA
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/classify_lib.py
    label: Frozen gaia4xp classification clauses adapted to bulge colours
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/00_sample.py
    label: Roman 1054 bright point-like sample from cached tile master
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/01_canary.py
    label: TAP must-return canaries before matching
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/02_gaia_union.py
    label: Read-only reuse of cached bulgenew DR4 tile union
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/03_match.py
    label: PM-propagated matching to 2026.76 plus shifted controls
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/04_fetch_apxp.py
    label: Sequential AP-XP and AP-class fetch by source_id chunks
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/05_classify.py
    label: Frozen classification and coverage diagnostics
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/06_controls.py
    label: Shifted-control class counts
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/07_dedupe.py
    label: Dedupe against prior Roman lists at 2 arcsec
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/08_pixel.py
    label: L2 F213 pixel verification of ranked subset
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/09_figs_entry.py
    label: Figures tables and this entry generator
  data_inputs: Roman 1054 bulge2 tile masters read only; Gaia DR4 via ESA TAP and cached bulgenew tiles queried 2026-12-13
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope program 1054 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 XP classifications of Roman bulge (1054) bright point sources

## Claim
183273 unique Gaia DR4 sources match the frozen Roman 1054 bright point-like sample
(743979 Roman rows: ref_F213 15-19, nn_d>=2 arcsec; rules frozen 2026-12-13 16:05 UTC
in work/muse_bulgegaia4xp/RULES.md before any matching). Frozen gaia4xp XP-proxy classes
(unique): {unclassified: 115884, dwarf-like: 48695, giant-like: 12521, subdwarf-like: 6173}. Claimed-unusual (WD/subdwarf/giant-like, Roman-consistent,
DSC galaxy/quasar <=0.5) unique: 18691; strong supplementary HR-diagram
WD diagnostics (P3, MG>=10, BP-RP<=1): 214.
Pixel-verified subset: 21 of 30 checked. These are known Gaia stars with
XP-proxy classes and Roman characterisation, not newly discovered objects; no
distance/membership claim beyond the stated parallax tier (P3: parallax S/N>=3).

## Method
AP-XP (gaiadr4.ap_xp) GSP-Phot Teff/logg joined to PM-propagated (ref_epoch 2017.5 to Roman
2026.76) <2 arcsec matches; gaia_source reused read-only from the cached muse_gaiadr4bulgenew
tile survey with own TAP canary PASS (bright control + bulge cone, sequential, cached).
Classes copied exactly from muse_gaia4xp frozen rules; supplementary HR flags pre-stated.
Controls: Roman positions shifted +60 arcsec RA / -60 arcsec Dec: shift_ra60: matched 315588 unique 308317 claimed 61212 hr_wd 412; shift_dec_60: matched 314704 unique 307295 claimed 61223 hr_wd 444.
Crowding: bulge tile master median nn_d 0.68 arcsec; sample nn_d>=2 leaves almost all
sources at 2-3 arcsec (see tables), so catalogue matches alone are never claimed --
pixel checks (L2 F213 growth/centroid/neighbour) gate the claimed subset.
Dedupe vs wdseq/metalpoorstars/bluecompact/gaia4xp/lmcxp/m13/bulgepm/bulgenss/exobulge/
bulge2 known variables at <2 arcsec (source_id for exobulge host): overlaps flagged in tables.
Skydex cones (match.py, 2 arcsec): claimed_nonoverlap: 2 match(es) in 2 finding(s): roman-j174700-285411-microlensing-candidate, roman-j175114-290014-bulge-brightening-candidates; strongHR_nonoverlap: 1 match(es) in 1 finding(s): roman-white-dwarf-infrared-excess-search; pixel_pass: 0 match(es) in 0 finding(s) (match.py stdout recorded in 08b log; no output file written for zero matches).

## Pixel-verified strong-HR objects (21; known Gaia stars, XP-proxy HR diagnostics, Roman point-like)
- 4056615616363031936 ra=268.59527 dec=-28.73743 G=19.52 BP-RP=0.34 MG=13.28 plxsn=9.1 F213=18.07
- 4057366926367703808 ra=268.44792 dec=-28.66561 G=19.44 BP-RP=0.87 MG=12.12 plxsn=8.4 F213=18.41
- 4056575931052697856 ra=268.30039 dec=-29.18771 G=18.72 BP-RP=0.66 MG=10.07 plxsn=6.5 F213=18.07
- 4056348331905754752 ra=268.07823 dec=-30.35048 G=19.57 BP-RP=0.78 MG=11.49 plxsn=6.1 F213=17.86
- 4056509715493992576 ra=268.59837 dec=-29.45818 G=19.54 BP-RP=0.90 MG=12.40 plxsn=5.7 F213=17.36
- 4062605171562427008 ra=268.86290 dec=-28.75022 G=19.69 BP-RP=0.69 MG=13.01 plxsn=5.6 F213=17.25
- 4056384061804214528 ra=268.47554 dec=-29.95909 G=19.28 BP-RP=0.74 MG=11.30 plxsn=5.2 F213=18.17
- 4056362896174811392 ra=267.91991 dec=-30.28249 G=19.85 BP-RP=-1.12 MG=11.81 plxsn=5.1 F213=18.38
- 4056391552256931456 ra=268.22291 dec=-30.01673 G=19.60 BP-RP=0.41 MG=12.46 plxsn=5.0 F213=17.97
- 4056417738667158784 ra=267.78098 dec=-30.02143 G=19.03 BP-RP=0.98 MG=11.13 plxsn=4.9 F213=17.89
- 4056546896849682048 ra=268.95128 dec=-28.98821 G=19.16 BP-RP=0.84 MG=10.72 plxsn=4.6 F213=18.28
- 4062652343385093376 ra=269.15341 dec=-28.36913 G=19.31 BP-RP=0.11 MG=10.00 plxsn=4.5 F213=17.91
- 4057386030386934528 ra=268.29302 dec=-28.47298 G=19.75 BP-RP=0.89 MG=11.63 plxsn=4.5 F213=18.65
- 4056509307349103104 ra=268.53544 dec=-29.42980 G=19.02 BP-RP=0.88 MG=10.34 plxsn=4.5 F213=18.22
- 4056370627124719360 ra=267.88666 dec=-30.05068 G=19.58 BP-RP=0.76 MG=10.42 plxsn=4.4 F213=18.06
- 4062549676335301760 ra=269.18089 dec=-28.95367 G=19.90 BP-RP=0.57 MG=12.01 plxsn=4.2 F213=17.47
- 4063373352212113920 ra=268.64654 dec=-28.56638 G=19.53 BP-RP=0.39 MG=12.40 plxsn=4.1 F213=17.97
- 4056504149091527040 ra=268.55974 dec=-29.59909 G=19.71 BP-RP=0.79 MG=11.14 plxsn=4.0 F213=18.24
- 4057383693939675008 ra=268.28900 dec=-28.51362 G=19.69 BP-RP=0.97 MG=10.83 plxsn=3.9 F213=18.18
- 4057334044089561344 ra=268.11639 dec=-28.92783 G=19.60 BP-RP=0.79 MG=10.09 plxsn=3.8 F213=18.64
- 4056597160988583552 ra=268.70193 dec=-28.94759 G=19.48 BP-RP=0.53 MG=10.23 plxsn=3.7 F213=18.05
These pass L2 F213 point-source growth/centroid/neighbour checks; their WD-like
interpretation rests on the stated P3 parallax tier and is NOT claimed as a proven
white-dwarf identification (GSP-Phot logg and crowded-field astrometry caveats above).

## Figures
![HR diagram and AP-XP coverage](hr_coverage.png)
![Class counts real vs controls](class_counts.png)

## Limits / not checked
Per-source XP coefficient spectra: not in gaiadr4 TAP (not checked). Tile master has no
sharpness/extinction/SNR columns (not checked per source). Extinction in the bulge makes
Gaia G/AP-XP coverage strongly incomplete for true bulge members (coverage vs G in figure);
XP-classifiable sources are biased to foreground/low-extinction stars. Frozen WD-like uses
GSP-Phot logg which cannot reach WD values in the gaia4xp calibration sample (max logg there
5.43) -- frozen WD count and supplementary HR diagnostics are both reported per object.
Pixel subset is capped/ranked as frozen; unpixelchecked census objects are not individually claimed.
Latent/persistence test inapplicable as frozen (multi-exposure tile master; no single-date claim).
SIMBAD/NED fresh cones: not checked beyond on-disk lists/Skydex (stated).

