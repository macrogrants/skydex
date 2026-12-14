---
id: roman-ecliptic-gaia-dr4-xp-classification
name: 'Gaia DR4 XP classifications of Roman ecliptic (1020/1083) bright point sources and their limits'
short_description: 'DR4 XP classes for Roman 1020/1083 bright point sources; pixel-pass HR diagnostics'
claim: 'A dated frozen rule (2026-12-14 09:42 UTC, before any Gaia matching) defined a bright point-like Roman ecliptic sample (15<=mF158<=22, S/N F158>=20, ext F158<0.2, nn>=2 arcsec; 120099 rows in 21 subfields of programs 1020 and 1083) and matched it to Gaia DR4 with per-field proper-motion propagation to each subfield Roman epoch (<2 arcsec; 50344 unique sources, median sep 0.004 arcsec real vs shift_ra60: matched 1098 unique 1095 claimed 116 hr_wd 12; shift_dec_60: matched 1186 unique 1180 claimed 98 hr_wd 14). AP-XP coverage vs G is in the tables and figure. Frozen gaia4xp XP-proxy classes (unique) are WD-like 0, subdwarf-like 3858, giant-like 1012, dwarf-like 16162, unclassified 29312; claimed-unusual unique 4833. Frozen WD-like is 0 (GSP-Phot logg max 5.4893 in this sample, as in the deep-field and bulge calibrations). Supplementary strong HR diagnostics (P3 parallax S/N>=3, MG>=10, BP-RP<=1, xp_ok, RUWE<=1.4) ranked for pixel checks: 8 of 30 pass L2 point-source growth, centroid and neighbour checks. All are known Gaia sources; no WD identification, distance, or membership is claimed beyond the stated P3 tier, and no object is claimed as new.'
claim_type: measurement
status: candidate
kind: ecliptic-gaia-dr4-xp-classification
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
  figure: findings/assets/roman-ecliptic-gaia-dr4-xp-classification/hr_coverage.png
  figure_caption: 'Left: HR diagram (P3 only) coloured by frozen XP class. Right: AP-XP presence vs G.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1020 and 1083
- Gaia DR4 gaiadr4.gaia_source plus ap_xp plus ap_class via ESA TAP / AIP partner TAP queried 2026-12-14 (ESA archive unavailable that day; AIP mirror used, see RULES Amendment A2)
summary_rows:
- label: 'Roman sample and matches'
  value: '120099 rows; 50344 unique'
  dim: '15<=mF158<=22 and S/N>=20 and ext<0.2 and nn>=2 arcsec in 21 ecliptic subfields; real matched 50364 rows'
- label: 'Frozen XP classes (unique)'
  value: 'WD 0 subdwarf 3858 giant 1012 dwarf 16162'
  dim: 'Copied exactly from gaia4xp frozen clauses; GSP-Phot logg maximum is in the tables'
- label: 'Claimed unusual and controls'
  value: '4833 real unique'
  dim: 'Compare shifted controls in the tables; no excess claim is made from catalogue counts alone'
- label: 'Pixel-verified strong HR diagnostics'
  value: '8 of 30'
  dim: 'Ranged L2 growth, centroid and neighbour checks; Skydex, SIMBAD and NED cones per object in the tables'
reproduce:
  command: sh findings/code/roman-ecliptic-gaia-dr4-xp-classification/run_all.sh
  files:
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/tables.txt
    label: Class counts controls per-field counts claimed and strong-HR lists pixel verdicts catalogue checks
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/run_all.sh
    label: Gated sequential chain sample canary union match fetch classify controls dedupe pixel checks entry
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/RULES.md
    label: Frozen dated rules 2026-12-14 with dedup distinction and all gates
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/taplib.py
    label: Sequential ESA TAP POST client with generic UA and backoff
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/pixlib.py
    label: Ranged L2 cutout reader adapted from the gaiadr4ecliptic pixel code
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/classify_lib.py
    label: Frozen gaia4xp classification clauses adapted to ecliptic colours
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/00_sample.py
    label: Roman ecliptic bright point-like sample from gaiadr4ecliptic quality samples enriched from parents
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/01_canary.py
    label: TAP must-return canaries before matching
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/02_gaia_union.py
    label: Read-only reuse of cached gaiadr4ecliptic DR4 cone tiles per subfield
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/03_match.py
    label: Per-field PM-propagated matching plus planted test and shifted controls
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/04_fetch_apxp.py
    label: Sequential AP-XP and AP-class fetch by source_id chunks
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/05_classify.py
    label: Frozen classification and coverage diagnostics
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/06_controls.py
    label: Shifted-control class counts
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/07_dedupe.py
    label: Dedupe against prior Roman and ecliptic sibling lists at 2 arcsec
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/08_pixel.py
    label: Ranged L2 pixel verification of the ranked subset with latent screen
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/09_skydex_simbad_ned.py
    label: Skydex match.py plus canary-first SIMBAD and NED cones for pixel-pass objects
  - path: findings/code/roman-ecliptic-gaia-dr4-xp-classification/10_figs_entry.py
    label: Figures tables and this entry generator
  data_inputs: Roman 1020/1083 public products via on-disk masters read only; Gaia DR4 via ESA/AIP partner TAP and cached gaiadr4ecliptic cones queried 2026-12-13 to 2026-12-14
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope programs 1020 and 1083 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 XP classifications of Roman ecliptic (1020/1083) bright point sources

## Claim
50344 unique Gaia DR4 sources match the frozen Roman ecliptic bright point-like sample
(120099 Roman rows: 15<=mF158<=22, S/N F158>=20, ext F158<0.2, nn>=2 arcsec,
21 subfields; rules frozen 2026-12-14 09:42 UTC in work/muse_gaiadr4eclipticxp/RULES.md
before any matching). Frozen gaia4xp XP-proxy classes (unique): WD-like 0,
subdwarf-like 3858, giant-like 1012,
dwarf-like 16162, unclassified 29312.
Claimed-unusual (WD/subdwarf/giant-like, Roman-consistent, DSC galaxy/quasar <=0.5) unique: 4833;
strong supplementary HR-diagram WD diagnostics (P3, MG>=10, BP-RP<=1, xp_ok, RUWE<=1.4): 60.
Pixel-verified subset: 8 of 30 checked. These are known Gaia stars with
XP-proxy classes and Roman characterisation, not newly discovered objects; no
distance or membership claim beyond the stated parallax tier (P3: parallax S/N>=3).

## Method
AP-XP (gaiadr4.ap_xp) GSP-Phot Teff/logg joined to per-field PM-propagated
matched (<2 arcsec) sources; planted matching test recovered 20/20 synthetic
rows before candidate counts were trusted. gaia_source reused read-only from
the cached gaiadr4ecliptic cone tiles with own TAP canary recorded in the
tables bundle chain (bright control plus ecliptic cone, sequential, cached).
Classes copied exactly from gaia4xp frozen rules; supplementary HR flags pre-stated.
AP-XP/AP-class retrieval used the AIP Gaia partner async TAP after the ESA
archive returned Temporarily unavailable on 2026-12-14 (ESA sync tried first
in the same client; must-return control row verified identical; RULES
Amendment A2 in the staged code bundle).
Controls: Roman positions shifted +60 arcsec RA / -60 arcsec Dec: shift_ra60: matched 1098 unique 1095 claimed 116 hr_wd 12; shift_dec_60: matched 1186 unique 1180 claimed 98 hr_wd 14.
Dedup distinction: the sibling gaiadr4ecliptic search measures DR4-only
presence, DR4 variability and high proper motion at 1 arcsec (its 16 headline
unknowns are flagged in dedupe here and never re-claimed); this search measures
AP-XP spectro-photometric classification of bright F158 point sources. The
wave-12 same-scope folders (eclipticxp4) were absent on disk at dedup time.
Dedupe vs gaiadr4ecliptic headline lists, gaia4xp, bulgegaia4xp, lmcxp, wdseq,
metalpoorstars, bluecompact and eclipticpm/eclipticvar/eclipticorphan/eclipticnss
tables at <2 arcsec or by source id where columns exist (inventory in tables.txt).
Skydex cones (match.py, 2 arcsec): claimed_nonoverlap: 31 match(es) in 8 finding(s): roman-j092338-265538-transient, roman-j092348-265845-transient, roman-j173931p725738-transient, roman-j174023p730300-transient, roman-old-claims-modern-verdicts, roman-orion-j05345802-deep-dimming, roman-white-dwarf-infrared-excess-search, roman-wise-infrared-excess-dimming-null; strongHR_nonoverlap: 45 match(es) in 2 finding(s): roman-old-claims-modern-verdicts, roman-white-dwarf-infrared-excess-search; pixel_pass: 9 match(es) in 2 finding(s): roman-old-claims-modern-verdicts, roman-white-dwarf-infrared-excess-search.
SIMBAD (Harvard TAP, Sirius canary) and NED (Antennae canary) 10 arcsec cones
were run on the pixel-pass subset only; per-object verdicts are in the body list
below and in tables.txt, with NOT CHECKED recorded wherever a canary or query failed.

## Pixel-verified strong-HR objects
- 1703141140603286016 s1020_p08 rid=21257 ra=248.05685 dec=+75.20998 G=17.23 BP-RP=-0.05 MG=11.95 plxsn=229.7 mF158=18.87 latent=pass est0 vs flux1.48e+05 () | SIMBAD n=1 GALEX J163213.6+751235 (WD*); NED n=-1 NOT CHECKED (canary fail)
- 624600566824086016 s1020_p03 rid=46938 ra=155.44242 dec=+19.09622 G=18.40 BP-RP=0.70 MG=13.79 plxsn=110.7 mF158=18.76 latent=pass est0 vs flux1.15e+05 () | SIMBAD n=1 SDSS J102146.32+190546.6 (WD*); NED n=-1 NOT CHECKED (canary fail)
- 6815202015929630592 s1020_p13 rid=144694 ra=321.87651 dec=-24.91850 G=18.28 BP-RP=0.16 MG=10.65 plxsn=26.8 mF158=19.70 latent=pass est0.883 vs flux9.84e+04 (back2:dist2.5px flux3.87e+04  | SIMBAD n=1 GALEX J212730.3-245505 (WD*); NED n=-1 NOT CHECKED (canary fail)
- 6561045573842717440 s1020_p18 rid=44237 ra=329.32262 dec=-47.98836 G=18.96 BP-RP=-0.22 MG=11.28 plxsn=20.0 mF158=20.84 latent=pass est0 vs flux7.48e+04 () | SIMBAD n=1 Gaia DR3 6561045573842717440 (WD*); NED n=-1 NOT CHECKED (canary fail)
- 2621218231511293952 s1020_p07 rid=102085 ra=337.31728 dec=-8.81251 G=19.01 BP-RP=-0.19 MG=11.41 plxsn=17.8 mF158=20.89 latent=pass est0 vs flux7.07e+04 () | SIMBAD n=1 GALEX J222916.1-084843 (WD*); NED n=-1 NOT CHECKED (canary fail)
- 4426753316597357312 s1020_p01 rid=44574 ra=239.72813 dec=+6.42644 G=18.91 BP-RP=-0.26 MG=10.34 plxsn=12.5 mF158=20.99 latent=pass est3.89 vs flux7.48e+04 (back1:dist0.1px flux3.24e+04 ) | SIMBAD n=1 GALEX J155854.8+062535 (WD*); NED n=-1 NOT CHECKED (canary fail)
- 6835892969339615360 s1020_p11 rid=76751 ra=319.20244 dec=-15.96829 G=19.89 BP-RP=0.34 MG=12.46 plxsn=9.9 mF158=21.19 latent=pass est0.177 vs flux3.25e+04 (back2:dist1.0px flux7.77e+03  | SIMBAD n=1 GALEX J211648.5-155804 (WD?); NED n=-1 NOT CHECKED (canary fail)
- 2621425283295200768 s1020_p07 rid=101121 ra=337.24909 dec=-8.40491 G=19.42 BP-RP=-0.15 MG=10.74 plxsn=8.1 mF158=21.13 latent=pass est0 vs flux5.19e+04 () | SIMBAD n=1 Gaia DR3 2621425283295200768 (WD?); NED n=-1 NOT CHECKED (canary fail)
These pass ranged-L2 point-source growth, centroid and neighbour checks; their
WD-like interpretation rests on the stated P3 parallax tier and is NOT claimed
as a proven white-dwarf identification (GSP-Phot logg and astrometry caveats
above). The catalogue-level latent predecessor screen is recorded per object
in tables.txt; claims rest on the multi-exposure catalogue parents.

## Figures
![HR diagram and AP-XP coverage](hr_coverage.png)
![Class counts real vs controls](class_counts.png)

## Limits / not checked
Per-source XP coefficient spectra: not in gaiadr4 TAP (not checked). AP-XP
exists only above the Gaia BP/RP flux limit; coverage vs G is reported per bin
and sources without an ap_xp row are unclassified by the frozen rule. Frozen
WD-like uses GSP-Phot logg which cannot reach WD values in the gaia4xp
calibration sample (maximum 5.43 there; this sample maximum is in the Claim);
frozen WD count and supplementary HR diagnostics are both reported per object.
NN for Orion and the 303 stare is computed within their parent masters
(stated adaptation); the 303 sample inherits the sibling 12-of-120-exposure
subset sensitivity. Sources brighter than mF158=15 are excluded by the
saturation guard and are not claimed. Pixel subset is capped and ranked as
frozen; unpixelchecked census objects are not individually claimed. SIMBAD
and NED cones cover the pixel-pass subset only, not the full census.

