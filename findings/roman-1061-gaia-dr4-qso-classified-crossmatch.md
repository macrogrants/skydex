---
id: roman-1061-gaia-dr4-qso-classified-crossmatch
name: "Gaia DR4 DSC/AP-class QSO-classified sources in the 1061 cone cross-matched to Roman 1061"
short_description: "DR4 DSC/AP QSO tiers in 1061 cone x Roman compactgal, shifted controls, dispositioned pool"
claim: "Catalogue cross-identification only; no AGN or redshift is claimed by this search beyond DR4 DSC tier labels plus the frozen gates in RULES.md (frozen 2026-12-14 before cone counts). Primary gaiadr4.qso_candidates JOIN gaia_source over 1061-cone TAP tiles (r=0.42deg tiles on a 0.6deg grid clipped to 1.3deg of 52.67917,-52.53056; ESA sync with the frozen AIP partner-tap fallback, canaries and failures cached and logged): DQ90 = classprob_dsc_combmod_quasar>=0.9 and exceeds galaxy. Headline UNKNOWN-OBJECTS further require ap_class agreement, a <=1.0arcsec ROMAN-POINT Roman 1061 compactgal counterpart (ext_f158==0, fwhm_f158<=0.6, snr158>=10, finite F158; sample finite m158 snr158>=5 with 1arcsec dedupe, epoch 2026.82), proper motion consistent with zero (D_ZERO<3), not foreground-parallax, ruwe not >1.4, not in any muse_gaiadr41061spec headline/unknown table on disk at runtime (concurrent sibling, prob>=0.5 plus redshift gates; overlap reported per row and the coordinator must re-scan its final tables), fresh SIMBAD and NED 10arcsec cones both checked clean within 10arcsec (top-60 cap ranked probQ desc; if NED is down rows are SIMBAD-CLEAN-NED-NOT-CHECKED, never uncatalogued), and no Skydex hit <=5arcsec. Shifted +60arcsec controls and a 20-point planted test are in 02_match.log.txt. Per-row tables, funnel, disposition log and the full query-cache manifest are in tables_bundle.txt; figures fig_sky.png, fig_pmplane.png and fig_cmd.png are attached. Staged files are this entry plus every file under reproduce.files (code copies, RULES.md, run_all.sh, tables_bundle.txt including the query-cache manifest, three PNG figures)."
claim_type: measurement
status: candidate
kind: gaia-dr4-qso-classified-1061-crossmatch
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope WFI commissioning program 1061 (compactgal master); Gaia DR4 TAP ESA sync with AIP partner fallback (gaia_source/qso_candidates/ap_class/galaxy_candidates/vari_agn), read-only sequential queries"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman commissioning + Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 (2026-12)
images:
  cutouts: []
  figure: findings/assets/roman-1061-gaia-dr4-qso-classified-crossmatch/fig_sky.png
  figure_caption: "DR4 DSC DQ90 sources in the 1061 cone: Roman-matched vs unmatched, headline pool circled, UNKNOWN final starred (counts in tables_bundle.txt)."
reproduce:
  command: "sh findings/code/roman-1061-gaia-dr4-qso-classified-crossmatch/run_all.sh"
  files:
    - path: findings/code/roman-1061-gaia-dr4-qso-classified-crossmatch/01_tap.py
      label: "staged file 01_tap.py"
    - path: findings/code/roman-1061-gaia-dr4-qso-classified-crossmatch/02_match.py
      label: "staged file 02_match.py"
    - path: findings/code/roman-1061-gaia-dr4-qso-classified-crossmatch/03_known.py
      label: "staged file 03_known.py"
    - path: findings/code/roman-1061-gaia-dr4-qso-classified-crossmatch/04_figs.py
      label: "staged file 04_figs.py"
    - path: findings/code/roman-1061-gaia-dr4-qso-classified-crossmatch/05_entry.py
      label: "staged file 05_entry.py"
    - path: findings/code/roman-1061-gaia-dr4-qso-classified-crossmatch/30_stage.py
      label: "staged file 30_stage.py"
    - path: findings/code/roman-1061-gaia-dr4-qso-classified-crossmatch/RULES.md
      label: "staged file RULES.md"
    - path: findings/assets/roman-1061-gaia-dr4-qso-classified-crossmatch/fig_cmd.png
      label: "staged file fig_cmd.png"
    - path: findings/assets/roman-1061-gaia-dr4-qso-classified-crossmatch/fig_pmplane.png
      label: "staged file fig_pmplane.png"
    - path: findings/assets/roman-1061-gaia-dr4-qso-classified-crossmatch/fig_sky.png
      label: "staged file fig_sky.png"
    - path: findings/code/roman-1061-gaia-dr4-qso-classified-crossmatch/run_all.sh
      label: "staged file run_all.sh"
    - path: findings/code/roman-1061-gaia-dr4-qso-classified-crossmatch/tables_bundle.txt
      label: "staged file tables_bundle.txt"
    - path: findings/code/roman-1061-gaia-dr4-qso-classified-crossmatch/taplib.py
      label: "staged file taplib.py"
  data_inputs: "Gaia DR4 TAP sequential read-only ESA sync with AIP partner fallback (UA sky-gaiadr41061qso/1.0, caches in tables_bundle.txt manifest); on-disk Roman 1061 compactgal master read-only; Harvard SIMBAD (CDS fallback) and NED TAP fresh cones (top-60 cap); Skydex match.py no rebuild"
viewer: figure
---

## Headline: UNKNOWN-OBJECTS table (frozen definition)

Headline unknowns n=0 (DQ90 cone n=377; pre-disposition pool n=3; pool dispositions {'SIMBAD-CLEAN-NED-NOT-CHECKED': 3}). Wording is DR4 DSC-QSO-classified candidate in the 1061 cone (unconfirmed); no AGN/redshift beyond the DR4 tier + gates stated in RULES.md. Distinct scope from muse_gaiadr4qsolmc (same recipe, LMC cone), muse_gaiadr4kepqso (same recipe, Kepler tile), muse_gaiadr41061xp (AP-XP stellar classes in this cone) and the concurrent muse_gaiadr41061spec (prob>=0.5 plus finite-redshift headline gates in this cone; runtime overlap guard and per-row overlap columns in 02_match.log.txt). If NED was down, no row can be UNCATALOGUED-CANDIDATE here and n=0 by the frozen honesty rule, with SIMBAD-clean rows labelled SIMBAD-CLEAN-NED-NOT-CHECKED.

No row passes every headline gate (see funnel in 02_match.log.txt and dispositions in known_log.txt, both in tables_bundle.txt). The pre-disposition pool, its failing gates and the SIMBAD/NED disposition of its top 60 are in pool_with_disposition.csv in the bundle; rows beyond the cap are NOT CHECKED by the frozen rule.

## Funnel, controls, planted test

```
runtime 2026-12-14T16:09:50+00:00 UTC
unit sanity known pair sep=788.0 arcsec (expect ~788)
qso_candidates tileunion unique n=643
DQ50=441 DQ90=377 DQ90Z=303 DQ90-NOZ=74 cone<=1.3=643/643
apclass_dq90_byid_all.csv n=377
galcand_dq90_byid_all.csv n=0
variagn_dq90_byid_all.csv n=319
DQ90 tiers: AP-AGREE=377 AP-DISAGREE-STAR=0 AP-OTHER=0 AP-MISSING=0 AP-NOT-CHECKED=0 GAL-PRESENT(DQ90)=0 VARIAGN-PRESENT(DQ90)=319
DQ90 PM: PM-XGAL=370 PM-MOVING=4 PM-MISSING=3 FG=0 ASTRO-BAD=0
Roman master rows=1120645 epoch=2026.82
Roman sample finite-m158 snr>=5 rows=654270 (pre-dedupe)
Roman sample after 1as dedupe rows=394136
PLANTED 0.3as recovered<=1as 20/20 (<=0.3as 0/20); shifted+60as recovered<=1as 4/20
FUNNEL real: DQ90 matched<=1as=38; DQ90+AP-AGREE matched<=1as=38; +PM-XGAL matched<=1as=37; +ROMAN-POINT=7
FUNNEL shift_dec60: DQ90 matched<=1as=3; DQ90+AP-AGREE matched<=1as=3; +PM-XGAL matched<=1as=3
FUNNEL shift_ra60: DQ90 matched<=1as=7; DQ90+AP-AGREE matched<=1as=7; +PM-XGAL matched<=1as=7
matched<=1as all-DSC=82 <=0.3as=75 ring1-2=2 many-to-one(2nd<=1as among <=2as)=0
DQ90 matched<=1as=38 <=0.3as=38 ROMAN-POINT(DQ90)=7
dedupe scan NOT CHECKED ned_results.csv EmptyDataError('No columns to parse from file')
dedupe runtime scan: spec_headline_files=['headline_candidates_ranked.csv:214', 'known_verdicts.csv:100'] ids=214 spec_any ids=18435 xp_any ids=0 qsolmc_unk ids=0
pool_pre (all gates excl disposition/Skydex incl spec-headline guard)=3 (pre-guard=7)
DQ90 matched overlaps: spec_any=38 spec_headline=30 1061xp=0 qsolmc_unk=0
pool_pre rows=3 top60_coned=3
```

## Disposition log (SIMBAD/NED canaries and cones, Skydex)

```
SIMBAD/NED cones for headline pool top60 n=3 (pool_pre n=3); 2026-12-14T16:09:56+00:00 UTC
SIMBAD canary Sirius: PASS via https://simbad.harvard.edu/simbad/sim-tap/sync rows=47 err=
NED canary ULAS field: FAIL via None rows=None err=HTTP 502 head='<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>502 Proxy Error</title>\n</head><body>\n<h1>Proxy Error</h1>\n<p>The proxy server received a'
4735786006069956864 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
4735675367712348544 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
4735767554890346880 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
Skydex csv match rc=0 head=skydex commit: 6811e07d310a36a405aadf2d179b64be067b9074 2026-12-14T15:04:33Z
3 query position(s), radius 5.0 arcsec: 0 match(es) in 0 Skydex finding(s)

Skydex matches rows=0 (no output file written by match.py; rc=0 stdout above)
Skydex matches rows=0 cols=['query']
Skydex idcol=query hits n=0 []
Skydex --program 1061 rc=0 chars=4884 head=skydex commit: 6811e07d310a36a405aadf2d179b64be067b9074 2026-12-14T15:04:33Z | roman_program                                                         finding_id                                           kind                                                                             name |          1061                                                        boscon-wd01                          white-dwarf-candidate                                                                      BOSCON WD01 |          1061                                      roman-1061-abell3128-dropouts                 photometric-dropout-candidates                                   7 Roman 1061 (Abell 3128) Photometric Dropouts |          1061                                 roman-bcg-envelope-profiles-limits                
UNKNOWN final n=0 (pool_pre=3 top60coned=3 skydex_hits_pool=0)
dispositions top60:
disposition
SIMBAD-CLEAN-NED-NOT-CHECKED    3
dispositions pool_pre:
disposition
SIMBAD-CLEAN-NED-NOT-CHECKED    3
```

## Not checked / failed / limits

- Pixel/latent test NOT RUN: every row rests on Gaia catalogue positions propagated to epoch 2026.82 plus multi-exposure compactgal master aggregates (snr158/fwhm/ext/colours recorded per row); no single-epoch or single-visit claim is made, so the predecessor-exposure latent test is inapplicable as frozen.
- No Roman colour gate and no epoch-variability gate (Gaia bp_rp and Roman F062/F158/F213 colours are characterised per row, never cut post-hoc; 1061 is a single-visit field in this master and per-epoch 1061 variability is muse_1061varnative scope, NOT CHECKED here). No magnitude-range cut is frozen; Roman saturation is characterised only by the per-row m158/snr158 values.
- Spec dedupe is a runtime scan (timestamped in 02_match.log.txt) against the concurrent muse_gaiadr41061spec tables; if that agent had not yet written headline/unknown tables, the guard reads no prior spec headline on disk at runtime and the coordinator must re-scan its final tables before any PR.
- Fresh SIMBAD/NED cones cover only the frozen top-60 of the pre-disposition pool (ranked probQ desc, sep asc, G asc); pool rows beyond 60 are SIMBAD/NED-NOT-CHECKED and cannot be headline.
- Supporting-table failures are NOT CHECKED per query in raw/tap_log.txt; partial ap_class coverage is labelled per row (AP-MISSING/AP-NOT-CHECKED) and such rows cannot be headline.
- Tiles failing after retries are NOT CHECKED tiles (logged in tap_log.txt); tile geometry was not changed to recover them.
- No redshift is measured; redshift_qsoc values in headline rows are DR4 catalogue provenance only.
- Full per-row tables (matched_all.csv, candidates_dq90.csv, headline_pool_pre.csv) live in work/ and are rebuilt by the staged scripts; tables_bundle.txt carries the pool/disposition tables (truncated at 60 rows only if the file-limit truncation stated there triggered) plus the query-cache manifest.

