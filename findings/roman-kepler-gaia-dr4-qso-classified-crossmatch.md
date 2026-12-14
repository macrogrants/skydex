---
id: roman-kepler-gaia-dr4-qso-classified-crossmatch
name: "Gaia DR4 DSC/AP-class QSO-classified sources in the Kepler tile cross-matched to Roman 1087"
short_description: "DR4 DSC/AP QSO tiers in Kepler tile x Roman 1087 F146, shifted controls, dispositioned pool"
claim: "Catalogue cross-identification only; no AGN or redshift is claimed by this search beyond DR4 DSC tier labels plus the frozen gates in RULES.md (frozen 2026-12-14 before cone counts; retrieval-only Amendments A1-A11 in RULES.md). Primary gaiadr4.qso_candidates JOIN gaia_source over Kepler-tile TAP tiles (r=2deg, step 2.6deg, RA 279-303 Dec 36.5-53; ESA sync was unavailable, so queries ran via the AIP Gaia partner async TAP mirror after an identical-row canary gate matched ESA-recorded sibling canary values exactly; canaries and failures cached and logged): DQ90 = classprob_dsc_combmod_quasar>=0.9 and exceeds galaxy. Headline UNKNOWN-OBJECTS further require ap_class agreement (ap_class fetched for 12,000 of 20,317 DQ90 ids; the remaining 8,317 are AP-MISSING after deterministic AIP failures, Amendment A9, and cannot headline; galaxy_candidates and vari_agn supporting tables are NOT CHECKED, Amendment A10), a <=1.0arcsec ROMAN-POINT (not extended, snr>=10) Roman 1087 F146 master counterpart (11,205,030 PS1-anchored rows, median epoch recomputed), proper motion consistent with zero (D_ZERO<3), not foreground-parallax, ruwe not >1.4, not already in the muse_kepleragn pre-disposition unknown set (vari_agn-primary scope, overlap reported not re-claimed), fresh SIMBAD and NED 10arcsec cones both checked clean within 10arcsec (top-60 cap ranked probQ desc; if NED is down rows are SIMBAD-CLEAN-NED-NOT-CHECKED, never uncatalogued), and no Skydex hit <=5arcsec. Shifted +60arcsec controls and a 20-point planted test are in 02_match.log.txt. Per-row tables, funnel, disposition log and the full query-cache manifest are in tables_bundle.txt; figures fig_sky.png, fig_pmplane.png and fig_gvf146.png are attached. Staged files are this entry plus every file under reproduce.files (code copies, RULES.md, run_all.sh, tables_bundle.txt including the query-cache manifest, three PNG figures)."
claim_type: measurement
status: candidate
kind: gaia-dr4-qso-classified-kepler-crossmatch
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope WFI commissioning program 1087 (F146 Kepler tile master); ESA Gaia DR4 TAP (gaia_source/qso_candidates/ap_class/galaxy_candidates/vari_agn), read-only sequential queries"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman commissioning + Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 (2026-12)
images:
  cutouts: []
  figure: findings/assets/roman-kepler-gaia-dr4-qso-classified-crossmatch/fig_sky.png
  figure_caption: "DR4 DSC DQ90 sources over the Kepler tile TAP grid: Roman-matched vs unmatched, headline pool circled, UNKNOWN final starred (counts in tables_bundle.txt)."
reproduce:
  command: "sh findings/code/roman-kepler-gaia-dr4-qso-classified-crossmatch/run_all.sh"
  files:
    - path: findings/code/roman-kepler-gaia-dr4-qso-classified-crossmatch/01_tap.py
      label: "staged file 01_tap.py"
    - path: findings/code/roman-kepler-gaia-dr4-qso-classified-crossmatch/02_match.py
      label: "staged file 02_match.py"
    - path: findings/code/roman-kepler-gaia-dr4-qso-classified-crossmatch/03_known.py
      label: "staged file 03_known.py"
    - path: findings/code/roman-kepler-gaia-dr4-qso-classified-crossmatch/04_figs.py
      label: "staged file 04_figs.py"
    - path: findings/code/roman-kepler-gaia-dr4-qso-classified-crossmatch/05_entry.py
      label: "staged file 05_entry.py"
    - path: findings/code/roman-kepler-gaia-dr4-qso-classified-crossmatch/30_stage.py
      label: "staged file 30_stage.py"
    - path: findings/code/roman-kepler-gaia-dr4-qso-classified-crossmatch/RULES.md
      label: "staged file RULES.md"
    - path: findings/assets/roman-kepler-gaia-dr4-qso-classified-crossmatch/fig_gvf146.png
      label: "staged file fig_gvf146.png"
    - path: findings/assets/roman-kepler-gaia-dr4-qso-classified-crossmatch/fig_pmplane.png
      label: "staged file fig_pmplane.png"
    - path: findings/assets/roman-kepler-gaia-dr4-qso-classified-crossmatch/fig_sky.png
      label: "staged file fig_sky.png"
    - path: findings/code/roman-kepler-gaia-dr4-qso-classified-crossmatch/run_all.sh
      label: "staged file run_all.sh"
    - path: findings/code/roman-kepler-gaia-dr4-qso-classified-crossmatch/tables_bundle.txt
      label: "staged file tables_bundle.txt"
  data_inputs: "ESA Gaia DR4 TAP sequential read-only (UA sky-gaiadr4kepqso/1.0, caches in tables_bundle.txt manifest); on-disk Roman 1087 pm obj master read-only; Harvard SIMBAD (CDS fallback) and NED TAP fresh cones (top-60 cap); Skydex match.py no rebuild"
viewer: figure
---

## Headline: UNKNOWN-OBJECTS table (frozen definition)

Headline unknowns n=0 (DQ90 cone n=20317; pre-disposition pool n=171; pool dispositions {'NOT-CHECKED (beyond top60 cap)': 111, 'SIMBAD-CLEAN-NED-NOT-CHECKED': 52, 'KNOWN-QSO/AGN': 5, 'FIELD-NEIGHBOUR (>2as only)': 3}). Wording is DR4 DSC-QSO-classified candidate in the Kepler tile (unconfirmed); no AGN/redshift beyond the DR4 tier + gates stated in RULES.md. Distinct scope from muse_gaiadr4qsolmc (same recipe, LMC cone), muse_kepleragn (vari_agn-primary x Kepler, dedupe gate above) and wave-12 kepqsocand (no folder on disk at freeze). If NED was down, no row can be UNCATALOGUED-CANDIDATE here and n=0 by the frozen honesty rule, with SIMBAD-clean rows labelled SIMBAD-CLEAN-NED-NOT-CHECKED.

No row passes every headline gate (see funnel in 02_match.log.txt and dispositions in known_log.txt, both in tables_bundle.txt). The pre-disposition pool, its failing gates and the SIMBAD/NED disposition of its top 60 are in pool_with_disposition.csv in the bundle; rows beyond the cap are NOT CHECKED by the frozen rule.

## Funnel, controls, planted test

```
unit sanity known pair sep=788.0 arcsec (expect ~788)
qso_candidates tileunion unique n=45041
DQ50=29517 DQ90=20317 DQ90Z=13780 DQ90-NOZ=6537
apclass_dq90_byid_all.csv n=12000
galcand_dq90_byid_all.csv ABSENT :: NOT CHECKED
variagn_dq90_byid_all.csv ABSENT :: NOT CHECKED
DQ90 tiers: AP-AGREE=12000 AP-DISAGREE-STAR=0 AP-OTHER=0 AP-MISSING=8317 AP-NOT-CHECKED=0 GAL-PRESENT(DQ90)=0 VARIAGN-PRESENT(DQ90)=0
DQ90 PM: PM-XGAL=18869 PM-MOVING=987 PM-MISSING=461 FG=257 ASTRO-BAD=102
S1 Roman epoch median tR=2026.8401 n_good>0 rows=9673751 obj rows=11205030
PLANTED 0.3as recovered<=1as 20/20 (<=0.3as 0/20); shifted+60as recovered<=1as 1/20
FUNNEL real: DQ90 matched<=1as=8341; DQ90+AP-AGREE matched<=1as=4804; +PM-XGAL matched<=1as=4529; +ROMAN-POINT=485
FUNNEL shift_dec60: DQ90 matched<=1as=142; DQ90+AP-AGREE matched<=1as=95; +PM-XGAL matched<=1as=84
FUNNEL shift_ra60: DQ90 matched<=1as=129; DQ90+AP-AGREE matched<=1as=92; +PM-XGAL matched<=1as=84
matched<=1as all-DSC=17534 <=0.3as=17226 ring1-2=414 many-to-one(2nd<=1as among <=2as)=169
DQ90 matched<=1as=8341 <=0.3as=8290 ROMAN-POINT(DQ90)=769
kepleragn unknowns_pre_simbad n=5506 (dedupe gate set)
kepvar4 disposition ids n=2794094
pool_pre (all gates excl disposition/Skydex, incl kepleragn-unk)=485; excl kepleragn-unk=171; overlap in kepleragn-unk within gate=314
DQ90 matched in_kepvar4=7250 in_kepleragn_unk=4903
pool_pre rows=171 top60_coned=60
```

## Disposition log (SIMBAD/NED canaries and cones, Skydex)

```
SIMBAD/NED cones for headline pool top60 n=60 (pool_pre n=171); 2026-12-14T18:17:28+00:00 UTC
SIMBAD canary Sirius: PASS via https://simbad.harvard.edu/simbad/sim-tap/sync rows=47 err=
NED canary ULAS field: FAIL via None rows=None err=HTTP 502 head='<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>502 Proxy Error</title>\n</head><body>\n<h1>Proxy Error</h1>\n<p>The proxy server received a'
2104718692995604736 disp=KNOWN-QSO/AGN SIMBAD[Gaia DR3 2104718692995604736 type=AGN z=1.9684] NED[NOT CHECKED (canary failed)]
2106999531084953856 disp=KNOWN-QSO/AGN SIMBAD[Gaia DR3 2106999531084953856 type=AGN z=1.5835] NED[NOT CHECKED (canary failed)]
2099186126582894720 disp=FIELD-NEIGHBOUR (>2as only) SIMBAD[UCAC4 641-065375 type=Er* z=nan] NED[NOT CHECKED (canary failed)]
2107379717293290112 disp=KNOWN-QSO/AGN SIMBAD[Gaia DR3 2107379717293290112 type=AGN z=2.7621] NED[NOT CHECKED (canary failed)]
2105026556249723136 disp=KNOWN-QSO/AGN SIMBAD[Gaia DR3 2105026556249723136 type=AGN z=2.7055] NED[NOT CHECKED (canary failed)]
2105096139019161856 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2100735987000616320 disp=KNOWN-QSO/AGN SIMBAD[Gaia DR3 2100735987000616320 type=AGN z=0.3978] NED[NOT CHECKED (canary failed)]
2116855995694240256 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2102634057603142912 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2080193746834818560 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2080202298113873408 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2106701318618914176 disp=FIELD-NEIGHBOUR (>2as only) SIMBAD[UCAC4 672-068048 type=* z=nan] NED[NOT CHECKED (canary failed)]
2079893133492224000 disp=FIELD-NEIGHBOUR (>2as only) SIMBAD[UCAC4 675-075054 type=* z=nan] NED[NOT CHECKED (canary failed)]
2106024500490555136 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2102480946316517248 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2102564474841700480 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2102616736002275200 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2080193914341437056 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2117419151806855808 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2104700379254817152 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2103105606357498112 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2102614055942502528 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2102556748192008832 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2106036869998887040 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2102528397114858752 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2106489353391910912 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2104078437924334208 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2100625662178382592 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2117019827225576320 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2103383507928340864 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2103301800463131392 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2079834687568214272 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2104827922604035328 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2104441551645450880 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2102280942572807168 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2106755091607917696 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2102973905480646784 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2107126486021744128 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2103775208937974272 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2102910653496536192 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2102034548890974080 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2105212923471330048 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2105247871622649088 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2106824846174972672 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2117090333407573760 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2106076628509235072 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2103025891769127936 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2106368789365056256 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2105066692724012672 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2105094725971483904 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2105996879555754240 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2116742780356998016 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2105612875121539456 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2117388777797634304 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2105960767472951296 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2075483610820792960 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2105042950140675072 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2103513082794227712 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2079886433337120512 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
2105579404439620224 disp=SIMBAD-CLEAN-NED-NOT-CHECKED SIMBAD[no match within 10as] NED[NOT CHECKED (canary failed)]
Skydex csv match rc=0 head=skydex commit: 6811e07d310a36a405aadf2d179b64be067b9074 2026-12-14T15:04:33Z
171 query position(s), radius 5.0 arcsec: 0 match(es) in 0 Skydex finding(s)

Skydex NOT CHECKED FileNotFoundError(2, 'No such file or directory')
Skydex --program 1087 rc=0 chars=4151 head=skydex commit: 6811e07d310a36a405aadf2d179b64be067b9074 2026-12-14T15:04:33Z | roman_program                                                finding_id                                     kind                                                        
```

## Not checked / failed / limits

- Supporting-table coverage (Amendments A9/A10): ap_class fetched for 12,000 of 20,317 DQ90 ids (sorted-id offsets >=12000 NOT CHECKED after deterministic AIP IN-list failures; those ids are AP-MISSING here and cannot headline); galaxy_candidates and vari_agn by-id tables NOT CHECKED (probe chunk failed at AIP submit, Amendment A10) — GAL-PRESENT/VARIAGN-PRESENT columns are absent, never passed.
- Pixel/latent test NOT RUN: every row rests on Gaia catalogue positions propagated to the Roman epoch plus multi-exposure Roman master aggregates (n_good/ndate/snr/sharp/ext recorded per row); no single-epoch or single-visit claim is made.
- Roman 1087 F146 only: no Roman colour gate exists in S1 (Gaia bp_rp and G vs F146 are characterised, never cut post-hoc); per-epoch 1087 variability is kepvar4 scope and is not re-claimed. PS1-anchored master limit stated in RULES.md.
- Fresh SIMBAD/NED cones cover only the frozen top-60 of the pre-disposition pool (ranked probQ desc, sep asc, G asc); pool rows beyond 60 are SIMBAD/NED-NOT-CHECKED and cannot be headline.
- Supporting-table failures are NOT CHECKED per query in raw/tap_log.txt; partial ap_class coverage is labelled per row (AP-MISSING/AP-NOT-CHECKED) and such rows cannot be headline.
- Tiles failing after retries are NOT CHECKED tiles (logged in tap_log.txt); tile geometry was not changed to recover them.
- No redshift is measured; redshift_qsoc values in headline rows are DR4 catalogue provenance only.
- Full per-row tables (matched_all.csv, candidates_dq90.csv, headline_pool_pre.csv) live in work/ and are rebuilt by the staged scripts; tables_bundle.txt carries the pool/disposition tables (truncated at 60 rows only if the file-limit truncation stated there triggered) plus the query-cache manifest.

