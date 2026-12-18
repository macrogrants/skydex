---
id: roman-1007-gaia-dr4-qso-classified-crossmatch
name: "Gaia DR4 DSC/AP-class QSO-classified sources in program 1007 cross-matched to Roman"
short_description: "DR4 DSC/AP QSO tiers in program 1007 cone x Roman F146, controls, dispositioned pool"
claim: "Catalogue cross-identification only; no AGN or redshift is claimed by this search beyond DR4 DSC tier labels plus the frozen gates in RULES.md (frozen 2026-12-14 before cone counts). Primary gaiadr4.qso_candidates JOIN gaia_source in a single 1.0deg CIRCLE cone at RA 294.425 Dec 46.35 over Roman program 1007 (canaries, identical-row gate against ESA-recorded sibling caches, endpoint switch and failures cached and logged; endpoint order ESA sync then AIP partner async TAP once per run on ESA failure, Amendment A1, MAXREC 500000; if both endpoints fail the DSC counts are NOT CHECKED and the headline is 0 by construction, not a null result): DQ90 = classprob_dsc_combmod_quasar>=0.9 and exceeds galaxy. Headline UNKNOWN-OBJECTS further require ap_class agreement, a <=1.0arcsec ROMAN-POINT Roman 1007 F146 cluster counterpart (mag>=15, sharp 0.3-1.3, nearest-neighbour>=2arcsec, n_det>=3; median epoch recomputed), proper motion consistent with zero (D_ZERO<3), not foreground-parallax, ruwe not >1.4, outside prior selections (not in muse_kepleragn pre-disposition unknowns by source_id and not in muse_1007orphan unknowns by Roman rid; other overlaps reported), fresh SIMBAD and NED 10arcsec cones both checked clean within 10arcsec (top-60 cap ranked probQ desc; if NED is down rows are SIMBAD-CLEAN-NED-NOT-CHECKED, never uncatalogued), no Skydex hit <=5arcsec, and a pixel PASS on the best F146 L2 stamp (cap 30). Shifted +60arcsec controls and a 20-point planted test are in 02_match.log.txt. Per-row tables, funnel, disposition and pixel logs and the full query-cache manifest are in tables_bundle.txt; figures fig_sky.png, fig_pmplane.png and fig_gvf146.png are attached. Staged files are this entry plus every file under reproduce.files (code copies, RULES.md, run_all.sh, tables_bundle.txt including the query-cache manifest, three PNG figures)."
claim_type: measurement
status: candidate
kind: gaia-dr4-qso-classified-1007-crossmatch
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope WFI commissioning program 1007 (F146 mosaic); ESA Gaia DR4 TAP sync then AIP partner async (gaia_source/qso_candidates/ap_class/galaxy_candidates/vari_agn), read-only sequential queries"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman commissioning + Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 (2026-12)
images:
  cutouts: []
  figure: findings/assets/roman-1007-gaia-dr4-qso-classified-crossmatch/fig_sky.png
  figure_caption: "DR4 DSC DQ90 sources in the program 1007 cone: Roman-matched vs unmatched, headline pool circled, UNKNOWN final starred (counts in tables_bundle.txt). Placeholder only on the NOT CHECKED path if both TAP endpoints fail."
reproduce:
  command: "sh findings/code/roman-1007-gaia-dr4-qso-classified-crossmatch/run_all.sh"
  files:
    - path: findings/code/roman-1007-gaia-dr4-qso-classified-crossmatch/01_tap.py
      label: "staged file 01_tap.py"
    - path: findings/code/roman-1007-gaia-dr4-qso-classified-crossmatch/02_match.py
      label: "staged file 02_match.py"
    - path: findings/code/roman-1007-gaia-dr4-qso-classified-crossmatch/03_known.py
      label: "staged file 03_known.py"
    - path: findings/code/roman-1007-gaia-dr4-qso-classified-crossmatch/04_figs.py
      label: "staged file 04_figs.py"
    - path: findings/code/roman-1007-gaia-dr4-qso-classified-crossmatch/05_entry.py
      label: "staged file 05_entry.py"
    - path: findings/code/roman-1007-gaia-dr4-qso-classified-crossmatch/06_pixel.py
      label: "staged file 06_pixel.py"
    - path: findings/code/roman-1007-gaia-dr4-qso-classified-crossmatch/30_stage.py
      label: "staged file 30_stage.py"
    - path: findings/code/roman-1007-gaia-dr4-qso-classified-crossmatch/RULES.md
      label: "staged file RULES.md"
    - path: findings/assets/roman-1007-gaia-dr4-qso-classified-crossmatch/fig_gvf146.png
      label: "staged file fig_gvf146.png"
    - path: findings/assets/roman-1007-gaia-dr4-qso-classified-crossmatch/fig_pmplane.png
      label: "staged file fig_pmplane.png"
    - path: findings/assets/roman-1007-gaia-dr4-qso-classified-crossmatch/fig_sky.png
      label: "staged file fig_sky.png"
    - path: findings/code/roman-1007-gaia-dr4-qso-classified-crossmatch/run_all.sh
      label: "staged file run_all.sh"
    - path: findings/code/roman-1007-gaia-dr4-qso-classified-crossmatch/tables_bundle.txt
      label: "staged file tables_bundle.txt"
  data_inputs: "ESA Gaia DR4 TAP sync then AIP partner async sequential read-only (UA sky-gaiadr41007qso/1.0, caches in tables_bundle.txt manifest); on-disk Roman 1007 orphan sample master read-only; Harvard SIMBAD (CDS fallback) and NED TAP fresh cones (top-60 cap); Skydex match.py no rebuild; Roman L2 F146 stamps via public bucket for pixel cap 30"
viewer: figure
---

## Headline: UNKNOWN-OBJECTS table (frozen definition)

Headline unknowns n=0 (pre-pixel unknowns n=0; DQ90 cone n=179; pre-disposition pool n=11; pool dispositions {'SIMBAD-CLEAN-NED-NOT-CHECKED': 7, 'FIELD-NEIGHBOUR (>2as only)': 2, 'KNOWN-GALAXY': 1, 'KNOWN-OTHER<=2as': 1}). Wording is DR4 DSC-QSO-classified candidate in program 1007 (unconfirmed); no AGN/redshift beyond the DR4 tier + gates stated in RULES.md. Distinct scope from muse_gaiadr4qsolmc (same recipe, LMC cone), muse_gaiadr4kepqso (same recipe, Kepler tiles, ESA NOT CHECKED empty pool), muse_kepleragn (vari_agn-primary, dedupe gate above) and muse_gaiadr41007xp (AP-XP classification; AP-XP NOT CHECKED closeout). If NED was down, no row can be UNCATALOGUED-CANDIDATE here and n=0 by the frozen honesty rule, with SIMBAD-clean rows labelled SIMBAD-CLEAN-NED-NOT-CHECKED. If both TAP endpoints were down or the identical-row canary gate failed, DSC counts are NOT CHECKED and n=0 by construction (not a null result); rerun run_all.sh when TAP recovers.

No row passes every headline gate (see funnel in 02_match.log.txt, dispositions in known_log.txt, pixel verdicts in 06_pixel.log.txt, all in tables_bundle.txt). The pre-disposition pool, its failing gates, the SIMBAD/NED disposition of its top 60 and the pixel verdicts are in pool_with_disposition.csv, unknowns_prepixel.csv and pixel_verdicts.csv in the bundle; rows beyond the frozen caps are NOT CHECKED and cannot be headline.

## Funnel, controls, planted test

```
unit sanity known pair sep=788.0 arcsec (expect ~788)
qso_candidates coneunion unique n=411
DQ50=270 DQ90=179 DQ90Z=118 DQ90-NOZ=61
apclass_dq90_byid_all.csv n=179
galcand_dq90_byid_all.csv ABSENT :: NOT CHECKED
variagn_dq90_byid_all.csv ABSENT :: NOT CHECKED
DQ90 tiers: AP-AGREE=179 AP-DISAGREE-STAR=0 AP-OTHER=0 AP-MISSING=0 AP-NOT-CHECKED=0 GAL-PRESENT(DQ90)=0 VARIAGN-PRESENT(DQ90)=0
DQ90 PM: PM-XGAL=170 PM-MOVING=7 PM-MISSING=2 FG=1 ASTRO-BAD=0
Roman sample rows=52499 cols=['rid', 'ra', 'dec', 'mag', 'sharp_med', 'epoch_mjd', 'n_det', 'n_exp', 'n_visits', 'n_first', 'best_exp', 'best_det', 'best_x', 'best_y', 'first_exp', 'first_det', 'first_x', 'first_y', 'nn_arcsec']
Roman epoch median epoch_mjd=61358.97973 -> 2026.8712 (2026-11-14T23:30:48.856499200)
PLANTED 0.3as recovered<=1as 20/20 (<=0.3as 0/20); shifted+60as recovered<=1as 0/20
FUNNEL real: DQ90=179; DQ90+AP-AGREE=179; +PM-XGAL=170; +ROMAN-POINT=25
FUNNEL shift_dec60: DQ90=179; DQ90+AP-AGREE=179; +PM-XGAL=170; +ROMAN-POINT=1
FUNNEL shift_ra60: DQ90=179; DQ90+AP-AGREE=179; +PM-XGAL=170; +ROMAN-POINT=1
matched<=1as all-DSC=60 <=0.3as=60 ring1-2=0 many-to-one(2nd<=1as among <=2as)=0
DQ90 matched<=1as=30 <=0.3as=30 ROMAN-POINT(DQ90)=25
Roman sample mag range 15.55-21.50 sharp_med(matched DQ90) median=0.861
kepleragn unknowns_pre_simbad n=5506 (unknowns_pre_simbad.csv)
1007orphan unknown_objects rids n=33
gaiadr4kepqso headline_pool_pre (overlap only) NOT CHECKED FileNotFoundError(2, 'No such file or directory') (headline_pool_pre.csv)
1007nss disposition (overlap only) n=211 (disposition.csv)
1007xp table (overlap only) NOT CHECKED FileNotFoundError(2, 'No such file or directory') (classified_unique_dedupe.csv)
1007xp table (overlap only) NOT CHECKED FileNotFoundError(2, 'No such file or directory') (apxp_matched.csv)
1007xp classified tables absent/unreadable :: overlap NOT CHECKED for that list only (logged)
1007varnative unknown_objects n=35 position-match<=1as among matched=0
pool_pre (all gates excl disposition/Skydex/pixel, dedupe_ok=True)=11; gate-but-dedupe-fail=14
DQ90 matched overlaps: kepleragn_unk=17 orphan_unk=0 kepqso_pool=0 nss=0 xp_any=0 varnative=0
pool_pre rows=11 top60_coned=11
```

## Disposition log (SIMBAD/NED canaries and cones, Skydex) and pixel log

```
SIMBAD/NED cones for headline pool top60 n=11 (pool_pre n=11); 2026-12-14T16:21:25+00:00 UTC
SIMBAD canary Sirius: PASS via https://simbad.harvard.edu/simbad/sim-tap/sync rows=47 err=
NED canary ULAS field: FAIL via None rows=None err=HTTP 502 head='<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>502 Proxy Error</title>\n</head><body>\n<h1>Proxy Error</h1>\n<p>The proxy server received a'
2080097436495793024 disp=KNOWN-GALAXY SIMBAD[WISE J193913.98+462452.3 type=G z=0.39709434] NED[NOT CHECKED (canary failed)]
2128166091989650560 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2128109050530025088 disp=FIELD-NEIGHBOUR (>2as only) SIMBAD[2MASS J19372359+4621256 type=* z=nan] NED[NOT CHECKED (canary failed)]
2128118881717226368 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2128179011257997440 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2128169248790435328 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2128107710500088320 disp=KNOWN-OTHER<=2as SIMBAD[ZTF J193745.54+461645.2 type=RR* z=nan] NED[NOT CHECKED (canary failed)]
2128171795706572160 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2080096607561134464 disp=FIELD-NEIGHBOUR (>2as only) SIMBAD[UCAC4 682-070248 type=* z=nan] NED[NOT CHECKED (canary failed)]
2128141043741713920 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2128143139686194944 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
Skydex csv match rc=0 head=skydex commit: 6811e07d310a36a405aadf2d179b64be067b9074 2026-12-14T15:04:33Z
11 query position(s), radius 5.0 arcsec: 0 match(es) in 0 Skydex finding(s)

Skydex match.py wrote no output file (rc=0: 0 matches in stdout evidence) -> 0 hits
Skydex matches rows=0 cols=[]
Skydex idcol=None hits n=0 []
Skydex --program 1007 rc=0 chars=626 head=skydex commit: 6811e07d310a36a405aadf2d179b64be067b9074 2026-12-14T15:04:33Z | roman_program                                         finding_id                                 kind                                                                             name |          1007 roman-carina-orion-trapezium-quadruple-search-null                 multiple-star-search No Trapezium-type quadruple star in Roman's Carina and Orion images: a controlle |          1007       roman-kepler-transit-recovery-exomoon-limits exoplanet-transit-and-exomoon-search Roman 2.13 um transit recovery of KOI-217 b and exomoon search across 41 Kepler- | 
UNKNOWN prepixel n=0 (pool_pre=11 top60coned=11 skydex_hits_pool=0)
dispositions top60:
disposition
SIMBAD-CLEAN-NED-NOT-CHECKED    7
FIELD-NEIGHBOUR (>2as only)     2
KNOWN-GALAXY                    1
KNOWN-OTHER<=2as                1
dispositions pool_pre:
disposition
SIMBAD-CLEAN-NED-NOT-CHECKED    7
FIELD-NEIGHBOUR (>2as only)     2
KNOWN-GALAXY                    1
KNOWN-OTHER<=2as                1
```

```
prepixel unknowns=0 pixel_set=0 verdicts=0 pass=0 final=0
```

## Not checked / failed / limits

- Roman colour NOT CHECKED: the 1007 master used here is F146 clusters only (Gaia bp_rp and G vs F146 are characterised, never cut post-hoc); no epoch-variability gate (single-night mosaic; muse_1007varnative is that scope).
- Latent test stated inapplicable as frozen: the claim rests on Gaia catalogue positions propagated to the Roman epoch plus multi-exposure F146 clusters (n_det>=3) and a best-stamp pixel check, not a single-pixel discovery; no single-epoch claim is made for any row.
- Fresh SIMBAD/NED cones cover only the frozen top-60 of the pre-disposition pool; pool rows beyond 60 are SIMBAD/NED-NOT-CHECKED and cannot be headline. Pixel covers only the pre-pixel unknowns capped at 30; beyond-cap rows are PIXEL-NOT-CHECKED (cap).
- Supporting-table failures are NOT CHECKED per query in raw/tap_log.txt; partial ap_class coverage is labelled per row (AP-MISSING/AP-NOT-CHECKED) and such rows cannot be headline.
- Prior-selection lists absent or unreadable are logged per list in 02_match.log.txt; the two frozen dedupe gates (kepleragn source_id, orphan rid) block the headline entirely if either set is NOT CHECKED.
- No redshift is measured; redshift_qsoc values in headline rows are DR4 catalogue provenance only.
- Cone coverage: single 1.0deg CIRCLE at (294.425,46.35) covers the frozen 1007 box RA 293.55-295.30 Dec 45.80-46.90 (corners ~0.89deg projected); sources outside the cone are out of scope, stated in RULES.md.
- Full per-row tables (matched_all.csv, candidates_dq90.csv, headline_pool_pre.csv) live in work/ and are rebuilt by the staged scripts; tables_bundle.txt carries the pool/disposition/pixel tables (truncated at 60 rows only if the file-limit truncation stated there triggered) plus the query-cache manifest.

