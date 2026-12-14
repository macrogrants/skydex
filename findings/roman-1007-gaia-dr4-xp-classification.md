---
id: roman-1007-gaia-dr4-xp-classification
name: 'Gaia DR4 XP classifications of Roman program 1007 bright point sources and their limits'
short_description: 'DR4 XP classes for Roman 1007 bright point sources; pixel-pass strong HR subset listed'
claim: 'A dated frozen rule (2026-12-14 09:44 UTC, before any Gaia matching) defined a bright point-like Roman 1007 sample (F146 mag 15-20, nn>=2 arcsec, sharpness 0.3-1.3; 24755 rows from the muse_1007orphan F146 cluster cache) and matched it to Gaia DR4 with proper-motion propagation from ref_epoch 2017.5 to Roman epoch 2026.87 (<2 arcsec; 21453 unique sources). Planted pipeline test planted200 matched 200 mediansep 0.0. Frozen gaia4xp XP-proxy classes (unique) were WD-like 0, subdwarf-like 1847, giant-like 587, dwarf-like 9164, unclassified 9855. Claimed-unusual unique 2434; controls were shift_ra60 matched 1286 unique 1271 claimed 133 hr_wd 11; shift_dec_60 matched 1313 unique 1302 claimed 167 hr_wd 11. Frozen WD-like rests on GSP-Phot logg which may not reach WD values (see limits). Pixel checks (L2 F146 growth, centroid, neighbour) on the frozen ranked cap of 30 gave 26 passes. All subjects are known Gaia sources; no new object, WD identification, distance or membership is claimed beyond the stated P3 parallax tier.'
claim_type: measurement
status: candidate
kind: program-1007-gaia-dr4-xp-classification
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
  figure: findings/assets/roman-1007-gaia-dr4-xp-classification/hr_coverage.png
  figure_caption: 'Left HR diagram for P3 sources coloured by frozen XP class. Right AP-XP presence fraction vs Gaia G for unique matched sources.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1007
- Gaia DR4 ap_xp plus ap_class via ESA TAP queried 2026-12-14 (AIP async canary also PASS); gaia_source union reused read-only from muse_kepgaia4new cache (Amendment A2)
summary_rows:
- label: 'Roman sample and matches'
  value: '24755 rows; 21453 unique'
  dim: 'F146 15-20 and nn>=2 arcsec from muse_1007orphan cluster cache (read-only)'
- label: 'Frozen XP classes (unique)'
  value: 'WD 0 subdwarf 1847 giant 587 dwarf 9164'
  dim: 'Copied exactly from muse_gaia4xp clauses via muse_bulgegaia4xp PR1259'
- label: 'Claimed unusual and controls'
  value: '2434 real unique'
  dim: 'Shifted controls in tables (claimed rate vs shifted controls; see claim)'
- label: 'Pixel-verified subset'
  value: '26 of 30'
  dim: 'L2 F146 growth centroid neighbour checks on frozen ranked cap 30'
reproduce:
  command: sh findings/code/roman-1007-gaia-dr4-xp-classification/run_all.sh
  files:
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/tables.txt
    label: Class counts controls claimed and strong HR lists pixel verdicts cones dedupe
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/run_all.sh
    label: Sequential gated chain sample canary fetch match classify controls dedupe pixel known figs
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/RULES.md
    label: Frozen dated rules 2026-12-14 before matching
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/taplib.py
    label: Sequential ESA TAP POST client with backoff and generic UA
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/classify_lib.py
    label: Frozen gaia4xp classification clauses with neutral Roman colour
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/00_sample.py
    label: Roman 1007 bright point-like sample from orphan F146 cache
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/01_canary.py
    label: TAP must-return canaries before matching
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/02_gaia_fetch.py
    label: Cached Gaia DR4 box fetch in four sub-boxes with backoff
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/03_match.py
    label: PM-propagated matching to 2026.87 plus planted test and shifted controls
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/04_fetch_apxp.py
    label: Sequential AP-XP and AP-class fetch by source_id chunks
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/05_classify.py
    label: Frozen classification and coverage diagnostics
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/06_controls.py
    label: Shifted-control class counts
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/07_dedupe.py
    label: Dedupe against prior Roman lists at 2 arcsec
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/08_pixel.py
    label: L2 F146 pixel verification of ranked subset
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/08b_skydex.py
    label: Skydex index cones at 2 arcsec for three subsets
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/09_known.py
    label: SIMBAD and NED cones for pixel-pass finalists with canaries
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/10_figs_entry.py
    label: Figures tables and this entry generator
  data_inputs: Roman 1007 muse_1007orphan F146 cache read only; Gaia DR4 ap tables via ESA TAP queried 2026-12-14; gaia_source union from muse_kepgaia4new cache read only
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope program 1007 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 XP classifications of Roman program 1007 bright point sources

## Claim
21453 unique Gaia DR4 sources match the frozen Roman 1007 bright point-like sample
(24755 Roman rows, rules frozen 2026-12-14 09:44 UTC in work/muse_gaiadr41007xp/RULES.md
before any matching). Frozen XP-proxy classes (unique) are listed in the summary rows and tables.
Claimed-unusual (WD/subdwarf/giant-like, xp_ok, DSC galaxy/quasar <=0.5) unique is 2434.
Strong supplementary HR diagnostics (P3, MG>=10, BP-RP<=1) unique are 1.
Pixel-verified subset is 26 of 30 checked. These are known Gaia stars with XP-proxy
classes and Roman characterisation, not newly discovered objects; no distance or membership
claim beyond the stated parallax tier (P3 parallax S/N>=3).

## Method
AP-XP (gaiadr4.ap_xp) GSP-Phot joined to PM-propagated (2017.5 to 2026.87) <2 arcsec matches.
Gaia box RA 293.55-295.30 Dec 45.80-46.90 union reused read-only from the muse_kepgaia4new cached
DR4 cone survey (Amendment A2, ESA was down at fetch time); TAP canaries PASS on both the AIP partner
async endpoint and later ESA sync (control source plus 1007 cone, identical control row). AP-XP/AP-class
were fetched by source_id chunks via ESA TAP (Amendment A4/A6). Classes copied exactly from muse_gaia4xp via muse_bulgegaia4xp (PR1259).
Controls shifted +60 arcsec RA and -60 arcsec Dec: shift_ra60 matched 1286 unique 1271 claimed 133 hr_wd 11; shift_dec_60 matched 1313 unique 1302 claimed 167 hr_wd 11.
Planted pipeline test: planted200 matched 200 mediansep 0.0.
Dedupe vs prior 1007 and XP lists at <2 arcsec is in tables (overlap_any_prior; absent lists NOT CHECKED).
Skydex cones (match.py, 2 arcsec): claimed_nonoverlap 2 matches in 2 findings; strongHR_nonoverlap 1 matches in 1 findings; pixel_pass 1 matches in 1 findings.
SIMBAD and NED cones were run only for pixel-pass finalists, canary first, failures recorded as NOT CHECKED:
- 2128176052018809344 SIMBAD HIT<2as KIC 9775198(WD*,1.1as); LEDA 2283696(G,10.7as) NED NOT_CHECKED NED canary failed
- 2080474740782744960 SIMBAD neighbour>=2as KIC 9778386(*,24.5as) NED NOT_CHECKED NED canary failed
- 2128140631429965568 SIMBAD HIT<2as UCAC4 683-072897(*,0.3as); UCAC4 683-072899(*,22.9as); BOKS 34365(*,23.6as); BOKS 34279(dS*,29.6as) NED NOT_CHECKED NED canary failed
- 2128142005819490176 SIMBAD HIT<2as UCAC4 684-069261(*,0.3as); Gaia DR3 2128142005820939008(*,11.4as); 2MASS J19380341+4638179(mul,11.9as); Gaia DR3 2128142040179230720(*,13.1as) NED NOT_CHECKED NED canary failed
- 2128115583180259456 SIMBAD HIT<2as UCAC4 682-069403(*,0.1as); 2MASS J19353462+4614051(*,14.7as) NED NOT_CHECKED NED canary failed
- 2128124173114998272 SIMBAD HIT<2as UCAC4 683-072399(*,0.3as); UCAC4 683-072398(*,8.1as) NED NOT_CHECKED NED canary failed
- 2128149358803331840 SIMBAD HIT<2as 2MASS J19364777+4632454(*,0.3as); 2MASS J19364671+4632549(*,14.8as) NED NOT_CHECKED NED canary failed
- 2128121561774914304 SIMBAD HIT<2as 2MASS J19364491+4622270(*,0.3as); 2MASS J19364607+4622271(*,12.2as); 2MASS J19364603+4622415(*,18.9as) NED NOT_CHECKED NED canary failed
- 2128121012019139584 SIMBAD HIT<2as 2MASS J19370786+4622123(*,0.3as); UCAC4 682-069751(*,29.1as) NED NOT_CHECKED NED canary failed
- 2128118916075039360 SIMBAD HIT<2as 2MASS J19365592+4616418(*,0.3as) NED NOT_CHECKED NED canary failed
- 2128119671989269504 SIMBAD HIT<2as 2MASS J19364078+4618155(*,0.2as) NED NOT_CHECKED NED canary failed
- 2128122180250231552 SIMBAD pass no SIMBAD within 30as NED NOT_CHECKED NED canary failed
- 2128149049565660928 SIMBAD neighbour>=2as 2MASS J19364133+4631276(*,19.5as); UCAC4 683-072474(*,23.5as); 2MASS J19364104+4631379(*,25.2as) NED NOT_CHECKED NED canary failed
- 2128135408749666304 SIMBAD HIT<2as 2MASS J19375067+4632062(*,0.3as); UCAC4 683-072776(*,13.1as); Gaia DR3 2128135443109409152(*,26.5as) NED NOT_CHECKED NED canary failed
- 2128129876831806848 SIMBAD HIT<2as UCAC4 682-070101(*,0.0as); UCAC4 682-070103(*,12.8as); 2MASS J19383240+4623554(*,17.3as); Kepler-1068(*,23.2as); Kepler-1068b(Pl,23.2as) NED NOT_CHECKED NED canary failed
- 2128174097814832128 SIMBAD HIT<2as UCAC4 683-072289(*,0.2as); 2MASS J19353544+4632487(*,16.0as); TYC 3556-670-1(HB*,24.7as) NED NOT_CHECKED NED canary failed
- 2128131418719632000 SIMBAD HIT<2as 2MASS J19374386+4619128(*,0.3as); 2MASS J19374467+4618590(*,16.0as); 2MASS J19374208+4619250(*,22.0as) NED NOT_CHECKED NED canary failed
- 2128123069303321472 SIMBAD HIT<2as 2MASS J19363023+4622150(*,0.3as); Gaia DR3 2128123034943565440(*,8.6as); 2MASS J19362993+4622251(*,10.8as); 2MASS J19362928+4622323(*,20.1as) NED NOT_CHECKED NED canary failed
- 2128147503377555584 SIMBAD HIT<2as 2MASS J19373041+4635024(*,0.3as) NED NOT_CHECKED NED canary failed
- 2080475496696981376 SIMBAD pass no SIMBAD within 30as NED NOT_CHECKED NED canary failed
- 2080086716257342848 SIMBAD HIT<2as UCAC4 682-070255(*,0.2as); KIC 9595792(*,22.4as); ZTF J193921.26+461457.4(BY*,29.4as) NED NOT_CHECKED NED canary failed
- 2128106374770523776 SIMBAD HIT<2as KOI-5696(*,0.2as); ATO J294.2558+46.2198(EB*,9.3as); 2MASS J19370446+4613069(*,25.5as) NED NOT_CHECKED NED canary failed
- 2128164992484085888 SIMBAD HIT<2as 2MASS J19353268+4622335(*,0.1as) NED NOT_CHECKED NED canary failed
- 2128145785390514176 SIMBAD HIT<2as 2MASS J19365126+4628009(*,0.2as); Gaia DR3 2128145785384999552(*,11.5as); 2MASS J19365223+4628107(*,14.1as) NED NOT_CHECKED NED canary failed
- 2128131182501394688 SIMBAD HIT<2as BOKS 31458(Pu*,0.3as) NED NOT_CHECKED NED canary failed
- 2128104141387273344 SIMBAD HIT<2as 2MASS J19374570+4612252(*,0.2as); 2MASS J19374630+4612330(*,10.2as); 2MASS J19374827+4612301(*,27.1as) NED NOT_CHECKED NED canary failed

## Pixel-verified subset (known Gaia stars, XP-proxy diagnostics, Roman point-like)
- 2128176052018809344 ra=293.77779 dec=+46.58290 G=18.24 BP-RP=0.02 MG=11.70 plxsn=71.5 F146=19.52
- 2080474740782744960 ra=294.96035 dec=+46.55907 G=16.34 BP-RP=1.22 MG=6.47 plxsn=45.2 F146=15.84
- 2128140631429965568 ra=294.60520 dec=+46.56213 G=16.39 BP-RP=1.32 MG=6.50 plxsn=44.9 F146=15.80
- 2128142005819490176 ra=294.51125 dec=+46.63575 G=16.47 BP-RP=1.33 MG=6.59 plxsn=42.5 F146=15.86
- 2128115583180259456 ra=293.88872 dec=+46.23612 G=16.23 BP-RP=1.24 MG=6.10 plxsn=41.6 F146=15.76
- 2128124173114998272 ra=294.05891 dec=+46.42857 G=16.11 BP-RP=1.16 MG=5.73 plxsn=40.8 F146=15.70
- 2128149358803331840 ra=294.19899 dec=+46.54586 G=16.25 BP-RP=1.14 MG=6.02 plxsn=40.8 F146=15.91
- 2128121561774914304 ra=294.18708 dec=+46.37408 G=16.11 BP-RP=1.09 MG=5.83 plxsn=40.5 F146=15.82
- 2128121012019139584 ra=294.28279 dec=+46.37002 G=16.04 BP-RP=1.09 MG=5.71 plxsn=40.5 F146=15.77
- 2128118916075039360 ra=294.23299 dec=+46.27822 G=16.14 BP-RP=1.11 MG=5.85 plxsn=40.2 F146=15.81
- 2128119671989269504 ra=294.16988 dec=+46.30423 G=16.01 BP-RP=1.09 MG=5.63 plxsn=40.2 F146=15.72
- 2128122180250231552 ra=294.19216 dec=+46.43497 G=16.61 BP-RP=1.40 MG=6.69 plxsn=39.6 F146=15.92
- 2128149049565660928 ra=294.16573 dec=+46.52126 G=16.23 BP-RP=1.15 MG=5.92 plxsn=39.1 F146=15.87
- 2128135408749666304 ra=294.46115 dec=+46.53501 G=16.30 BP-RP=1.14 MG=6.03 plxsn=38.7 F146=15.95
- 2128129876831806848 ra=294.63985 dec=+46.39526 G=16.02 BP-RP=1.05 MG=5.51 plxsn=38.6 F146=15.81
- 2128174097814832128 ra=293.89878 dec=+46.55126 G=16.56 BP-RP=1.46 MG=6.91 plxsn=38.3 F146=15.79
- 2128131418719632000 ra=294.43275 dec=+46.32019 G=16.15 BP-RP=1.11 MG=5.78 plxsn=38.1 F146=15.83
- 2128123069303321472 ra=294.12597 dec=+46.37077 G=16.04 BP-RP=1.11 MG=5.62 plxsn=37.6 F146=15.70
- 2128147503377555584 ra=294.37672 dec=+46.58393 G=16.42 BP-RP=1.28 MG=6.19 plxsn=37.6 F146=15.90
- 2080475496696981376 ra=294.84961 dec=+46.59748 G=16.33 BP-RP=1.18 MG=6.00 plxsn=36.9 F146=15.92
- 2080086716257342848 ra=294.84253 dec=+46.24157 G=16.22 BP-RP=1.13 MG=5.96 plxsn=36.8 F146=15.87
- 2128106374770523776 ra=294.25912 dec=+46.22115 G=16.49 BP-RP=1.32 MG=6.38 plxsn=36.6 F146=15.91
- 2128164992484085888 ra=293.88624 dec=+46.37597 G=16.12 BP-RP=1.11 MG=5.56 plxsn=36.5 F146=15.85
- 2128145785390514176 ra=294.21355 dec=+46.46688 G=16.41 BP-RP=1.17 MG=6.05 plxsn=36.3 F146=15.99
- 2128131182501394688 ra=294.47486 dec=+46.29452 G=16.11 BP-RP=1.15 MG=5.73 plxsn=36.3 F146=15.66
- 2128104141387273344 ra=294.44042 dec=+46.20694 G=16.24 BP-RP=1.13 MG=5.96 plxsn=36.2 F146=15.91

## Figures
![HR diagram and AP-XP coverage](hr_coverage.png)
![Class counts real vs controls](class_counts.png)

## Limits / not checked
Per-source XP coefficient spectra are not in gaiadr4 TAP (NOT CHECKED). Roman multi-filter colour
consistency is NOT CHECKED (F146-only sample cache; neutral in the frozen rule). The orphan F146
cache has no per-source extinction or SNR column beyond sharpness median (used as frozen).
Frozen WD-like uses GSP-Phot logg whose calibration maximum in gaia4xp was 5.43; both the frozen
WD count and the supplementary HR diagnostics are reported per object so the method failure mode is visible.
Pixel subset is capped and ranked as frozen; census objects outside the cap are not individually verified.
Latent/persistence test is inapplicable as frozen (multi-exposure F146 clusters over one night, no
single-detection discovery claim); the single-night span means no Roman proper motion is used here.
SIMBAD and NED status is per pixel-pass row above; rows or services marked NOT CHECKED were not passed.
Skydex status is per subset above; a failed or absent run is marked NOT CHECKED there.
