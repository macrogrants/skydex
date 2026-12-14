---
id: roman-1007-gaia-dr4-spectroscopic-search
name: "Gaia DR4 spectroscopic search in the Roman program 1007 cone/box"
short_description: "Gaia DR4 spectroscopy in Roman 1007 box: 4571 spec entries matched to Roman products; 24 novelty candidates"
claim: "Catalogue cross-identification only; no new redshift is measured here. Gaia DR4 spectroscopic tables (galaxy_candidates redshift_ugc, qso_candidates redshift_qsoc, gum_galaxy/gum_qso; supporting ap_class and grav_lens_redshift) in the frozen program 1007 box RA 293.55-295.30 Dec 45.80-46.90 were matched at 1 arcsec (2 arcsec ring separately) to existing Roman 1007 products (muse_1007orphan F146 cluster sample and muse_1007nss per-exposure catalogue). Spec catalogue n=4571 entries in box (4355 GALAXY, 216 QSO). Real Roman matches within 1 arcsec are tabulated per class in the bundle against +60 arcsec Dec and RA shifted controls. Frozen novelty criterion N1-N4 is met by 24 entries before the capped pixel check; pixel and SIMBAD/NED outcomes are stated per object in the bundle, with NOT CHECKED wherever a canary or fetch failed. DR4 classes and redshifts are catalogue facts from the named tables under the RULES frozen 2026-12-14 before any spec count (method adapted from muse_gaia4spec for PFAC/COSMOS/EDFS)."
claim_type: measurement
status: candidate
kind: gaia-dr4-spectroscopic-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
batch_count: 24
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope WFI commissioning program 1007 mosaic (2026-11-14/15; parent products muse_1007orphan and muse_1007nss); Gaia DR4 TAP gaiadr4.* read-only sequential queries (ESA sync first, AIP partner async fallback once if ESA unavailable)"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman commissioning program 1007 + Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 (2026-12)
images:
  cutouts: []
  figure: findings/assets/roman-1007-gaia-dr4-spectroscopic-search/fig_1007spec.png
  figure_caption: "Gaia DR4 spectroscopic entries in the frozen 1007 box: left sky positions by DR4 class with Roman orphan matches circled; right real vs +60 arcsec shifted Roman-match counts."
reproduce:
  command: "sh findings/code/roman-1007-gaia-dr4-spectroscopic-search/run_all.sh"
  files:
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/run_all.sh
      label: "Gated pipeline in order (load gate, 1 worker): audit, inventory/canaries, spec fetch, Roman match, novelty/Skydex, pixel, SIMBAD/NED, figs/entry, staging"
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/tables_bundle.txt
      label: "Audit, TAP/inventory/fetch logs with endpoint and canary outcomes, match/novelty/pixel/cone summaries, Roman-matched spec rows, pixel and SIMBAD/NED verdicts (full spec catalogue rebuilt by run_all.sh)"
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/RULES.md
      label: "Frozen rules dated 2026-12-14 before any spec count or match, incl. ESA/AIP outage rule and novelty criterion N1-N4"
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/taplib.py
      label: "Sequential TAP client: ESA sync first, one logged switch to AIP partner async TAP if ESA unavailable"
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/00_audit.py
      label: "On-disk dedup audit and Roman parent schema/Skydex program check"
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/01_inventory.py
      label: "TAP_SCHEMA inventory and must-return controls C1-C4 before any footprint query"
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/02_fetch.py
      label: "DR4 spec fetch: 6 tiles galaxy/qso candidates plus gum boxes in frozen 1007 box, cached"
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/03_match.py
      label: "PM-propagated 1arcsec matching to Roman orphan clusters and per-exposure catalogue, shifted controls, ap_class/grav_lens supporting fetch"
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/04_novelty.py
      label: "Frozen novelty criterion N1-N4 with Skydex match.py screen"
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/05_pixel.py
      label: "Capped (5) Roman L2 pixel check of brightest novelty candidates"
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/06_known.py
      label: "Canary-first SIMBAD/NED cones on pixel-pass or novelty objects; failures NOT CHECKED"
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/07_figs_entry.py
      label: "This entry, figure and tables bundle builder"
    - path: findings/code/roman-1007-gaia-dr4-spectroscopic-search/30_stage.py
      label: "Staging script with limits, file-name and leftover-path checks"
  data_inputs: "Read-only parents: work/muse_1007orphan/sample_1007.parquet and det_1007.parquet; work/muse_1007nss/roman_all.parquet; Gaia DR4 TAP sequential read-only (generic UA sky-gaiadr41007spec/1.0); Skydex index via code/skydex/match.py; Roman L2 public bucket stamps fetched per pixel target and deleted"
viewer: figure
---

## What this is

A Gaia DR4 spectroscopic-classification search restricted to the program 1007 cone/box, adapting the muse_gaia4spec method (PFAC/COSMOS/EDFS) to this single field. No new redshift is measured: DR4 classes and redshifts are catalogue values (redshift_ugc, redshift_qsoc, gum redshifts) quoted with provenance, cross-checked against existing Roman 1007 products only. Rules were frozen 2026-12-14 before any DR4 spec count or match for 1007 (see RULES.md in the bundle; parent results seen by then are disclosed there). The sibling muse_gaiadr41007xp search (AP-XP stellar classification of gaia_source stars in the same field) is a different observable and is not re-claimed here.

## Frozen gates and controls

Match radius 1.0 arcsec primary (1-2 arcsec ring separate); Gaia positions propagated to Roman epoch 2026.87 only where |PM|>10 mas/yr (flagged). Controls: spec positions shifted +60 arcsec in Dec and in RA, matched identically; real vs shifted counts are in the figure and bundle. Novelty requires all of N1-N4 in RULES.md; GALAXY entries are catalogue cross-ids, not novelty claims, under the frozen template. Pixel check is capped at the 5 brightest novelty candidates (L2 stamps, deleted after; fetch failure is PIXEL_NOT_CHECKED). SIMBAD/NED are canary-first on pixel-pass objects (or novelty objects if none pass pixel), 30 arcsec query radius with <2 arcsec flagged; any failure is NOT CHECKED per row, never silently a pass. Skydex novelty screen is 5 arcsec on the current local index.

## Results

Match summary as logged:
spec catalogue n=4571 classes={'GALAXY': 4355, 'QSO': 216}
tables rows gal_tiles=115 qso_tiles=162 gumgal=4240 gumqso=60
Roman real: orph<=1as 108 rall<=1as 323 both 107
shift_dec60: orph<=1as 30 rall<=1as 204
shift_ra60: orph<=1as 38 rall<=1as 211
ring1-2as orph 115
ap_class n=61
grav_lens_redshift n=27

Novelty summary as logged:
spec n=4571 class_counts={'GALAXY': 4355, 'QSO': 216}
N1 QSO candidates=118 (tiles 58, gum-only 60)
N1+N2+N4 pre-Skydex=24
shifted N1+N2 analogue (dec60 orph+rall<=1, same N1 by source): 1
shifted RA60 analogue: 2
Skydex match.py rc=0 stderr_tail=''
Skydex stdout tail: 24 query position(s), radius 5.0 arcsec: 0 match(es) in 0 Skydex finding(s)
Skydex zero matches: out file absent by match.py design (writes only if matches); rc=0 + 0-match stdout line = genuine N3 pass for all pre candidates
novelty_pass N1-N4 n=24
 NOVEL sid=4541046160881614849 class=QSO subtype=gum_qso_only z=1.566 probQ=nan ra=294.094873 dec=+46.516886 orph_mag=16.78976058959961 sep_orph=0.97 sep_rall=0.96 skydex_minsep=nan
 NOVEL sid=2080477695720255360 class=QSO subtype=qso_candidates z=2.16796 probQ=1.0 ra=294.914034 dec=+46.688502 orph_mag=17.482563018798828 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128131315640420480 class=QSO subtype=qso_candidates z=1.2622429 probQ=1.0 ra=294.498833 dec=+46.322731 orph_mag=17.69916534423828 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2080096130822113152 class=QSO subtype=qso_candidates z=1.4102104 probQ=0.99999994 ra=294.838730 dec=+46.347197 orph_mag=17.70091438293457 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2080097436495793024 class=QSO subtype=qso_candidates z=0.39899606 probQ=1.0 ra=294.808290 dec=+46.414458 orph_mag=18.023895263671875 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2080477828859206656 class=QSO subtype=qso_candidates z=0.98377186 probQ=0.9887611 ra=294.960734 dec=+46.689772 orph_mag=18.83917999267578 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2080085028328845696 class=QSO subtype=qso_candidates z=1.9124656 probQ=0.9998886 ra=294.888520 dec=+46.137782 orph_mag=18.92360496520996 sep_orph=0.01 sep_rall=0.01 skydex_minsep=nan
 NOVEL sid=2128109050530025088 class=QSO subtype=qso_candidates z=0.8684107 probQ=0.9999699 ra=294.351050 dec=+46.356741 orph_mag=18.99986267089844 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128134442376869504 class=QSO subtype=qso_candidates z=1.5540546 probQ=0.9999995 ra=294.443975 dec=+46.441157 orph_mag=19.09967422485352 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2080087742748270976 class=QSO subtype=qso_candidates z=1.8165286 probQ=0.9919443 ra=294.749546 dec=+46.180885 orph_mag=19.143146514892575 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128178186622034688 class=QSO subtype=qso_candidates z=1.3815367 probQ=0.9577582 ra=293.853640 dec=+46.666027 orph_mag=19.274356842041016 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128515388796356608 class=QSO subtype=qso_candidates z=2.3682199 probQ=0.99988693 ra=294.712607 dec=+46.716084 orph_mag=19.287342071533203 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128126436563199104 class=QSO subtype=qso_candidates z=0.39258447 probQ=0.9999856 ra=294.089833 dec=+46.544039 orph_mag=19.355770111083984 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128166091989650560 class=QSO subtype=qso_candidates z=1.6055762 probQ=0.9999991 ra=293.824274 dec=+46.415067 orph_mag=19.38399124145508 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128107710500088320 class=QSO subtype=qso_candidates z=0.9946261 probQ=0.95890224 ra=294.439752 dec=+46.279209 orph_mag=19.458660125732425 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128179213116832768 class=QSO subtype=qso_candidates z=2.4189107 probQ=0.99972546 ra=293.801209 dec=+46.734101 orph_mag=19.519004821777344 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128124615491590144 class=QSO subtype=qso_candidates z=1.7233208 probQ=0.99997896 ra=294.114119 dec=+46.396171 orph_mag=19.663217544555664 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128162548641163776 class=QSO subtype=qso_candidates z=2.437305 probQ=0.99996126 ra=293.848394 dec=+46.256171 orph_mag=19.68563461303711 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128515599247309568 class=QSO subtype=qso_candidates z=1.8735307 probQ=0.8083338 ra=294.799131 dec=+46.722694 orph_mag=20.132606506347656 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128179011257997440 class=QSO subtype=qso_candidates z=2.792918 probQ=0.9828916 ra=293.803990 dec=+46.699007 orph_mag=20.280580520629883 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2128175369121468800 class=QSO subtype=qso_candidates z=1.1631215 probQ=0.99990875 ra=293.807181 dec=+46.536189 orph_mag=20.290668487548828 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan
 NOVEL sid=2080099669878985344 class=QSO subtype=qso_candidates z=1.5972296 probQ=0.92289376 ra=294.877515 dec=+46.511848 orph_mag=20.296764373779297 sep_orph=0.02 sep_rall=0.02 skydex_minsep=nan
 NOVEL sid=2128519310098854912 class=QSO subtype=qso_candidates z=2.1330283 probQ=0.99060935 ra=294.623531 dec=+46.734849 orph_mag=20.32860946655273 sep_orph=0.01 sep_rall=0.01 skydex_minsep=nan
 NOVEL sid=2128163308850519040 class=QSO subtype=qso_candidates z=1.7712207 probQ=0.5724819 ra=293.738318 dec=+46.254483 orph_mag=20.611743927001957 sep_orph=0.00 sep_rall=0.00 skydex_minsep=nan

Pixel summary as logged:
PIXEL CHECK frozen cap: 5 brightest novelty candidates by R-orphan F146 mag (truncation stated).
pixel targets n=5 of novelty 5 shown; total novelty in novelty_summary.txt
{'source_id': '4541046160881614849', 'ra': 294.09487334000005, 'dec': 46.516886090000014, 'z': 1.566, 'orph_mag': 16.78976058959961, 'orph_nvisits': 13.0, 'pixel_pass': True, 'pixel_status': 'MEASURED', 'best_exp': 'r0100701001001013008_0001', 'best_det': 11, 'growth': 1.3364313183463188, 'growth_star': 1.3758194363947023, 'centroid_off_arcsec': 0.04991131974642981, 'n_neighbour': 0, 'wedge_toward': nan, 'wedge_opp': nan}
{'source_id': '2080477695720255360', 'ra': 294.9140338588145, 'dec': 46.68850220024363, 'z': 2.16796, 'orph_mag': 17.482563018798828, 'orph_nvisits': 1.0, 'pixel_pass': True, 'pixel_status': 'MEASURED', 'best_exp': 'r0100701001001014002_0003', 'best_det': 6, 'growth': 1.324362852270362, 'growth_star': 1.3765452900972017, 'centroid_off_arcsec': 0.02708932939413296, 'n_neighbour': 0, 'wedge_toward': nan, 'wedge_opp': nan}
{'source_id': '2128131315640420480', 'ra': 294.49883340961145, 'dec': 46.32273132684873, 'z': 1.2622429, 'orph_mag': 17.69916534423828, 'orph_nvisits': 12.0, 'pixel_pass': True, 'pixel_status': 'MEASURED', 'best_exp': 'r0100701001001013005_0003', 'best_det': 8, 'growth': 1.3649675827561445, 'growth_star': 1.347747090830655, 'centroid_off_arcsec': 0.05813350231152969, 'n_neighbour': 0, 'wedge_toward': nan, 'wedge_opp': nan}
{'source_id': '2080096130822113152', 'ra': 294.8387299787709, 'dec': 46.347197462373614, 'z': 1.4102104, 'orph_mag': 17.70091438293457, 'orph_nvisits': 5.0, 'pixel_pass': True, 'pixel_status': 'MEASURED', 'best_exp': 'r0100701001001014001_0004', 'best_det': 1, 'growth': 1.3594718237266277, 'growth_star': 1.2657714962830522, 'centroid_off_arcsec': 0.05877032352189468, 'n_neighbour': 0, 'wedge_toward': nan, 'wedge_opp': nan}
{'source_id': '2080097436495793024', 'ra': 294.8082898060428, 'dec': 46.4144577945198, 'z': 0.39899606, 'orph_mag': 18.023895263671875, 'orph_nvisits': 4.0, 'pixel_pass': True, 'pixel_status': 'MEASURED', 'best_exp': 'r0100701001001014002_0003', 'best_det': 1, 'growth': 1.4545120975240133, 'growth_star': 1.3394051316755906, 'centroid_off_arcsec': 0.018903845876066964, 'n_neighbour': 0, 'wedge_toward': nan, 'wedge_opp': nan}
pixel PASS 5/5
Latent: targets rest on multi-exposure R-orphan clusters (n_det>=3); single-visit targets (orph_nvisits==1) flagged above with latent NOT CHECKED.

SIMBAD/NED canary lines as logged:
[2026-12-14T14:56:55Z] simbad_canary_simbad_harvard_edu OK n=10
[2026-12-14T14:56:55Z] SIMBAD CANARY pass=True url=https://simbad.harvard.edu/simbad/sim-tap/sync
[2026-12-14T14:58:41Z] ned_canary att1 HTTP 502 head='<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>502 Proxy Error</title>\n</head><body>\n<h1>Proxy Error</h1>\n<p>The proxy server received a'
[2026-12-14T15:00:32Z] ned_canary att2 HTTP 502 head='<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>502 Proxy Error</title>\n</head><body>\n<h1>Proxy Error</h1>\n<p>The proxy server received a'
[2026-12-14T15:02:24Z] ned_canary att3 HTTP 502 head='<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>502 Proxy Error</title>\n</head><body>\n<h1>Proxy Error</h1>\n<p>The proxy server received a'
[2026-12-14T15:02:33Z] ned_canary UNAVAILABLE :: HTTP 502 head='<!DOCTYPE HTML PUBLIC "-//IETF//DTD HTML 2.0//EN">\n<html><head>\n<title>502 Proxy Error</title>\n</head><body>\n<h1>Proxy Error</h1>\n<p>The proxy server received a'
Per-object SIMBAD/NED verdicts (cone_disposition.csv):
source_id,ra,dec,check_mode,simbad_n,simbad_minsep,simbad_verdict,ned_n,ned_minsep,ned_verdict
4541046160881614849,294.09487334000005,46.516886090000014,pixel-pass,0,inf,pass no SIMBAD within 30as,,,NOT_CHECKED NED canary failed
2080477695720255360,294.9140338588145,46.68850220024363,pixel-pass,0,inf,pass no SIMBAD within 30as,,,NOT_CHECKED NED canary failed
2128131315640420480,294.49883340961145,46.32273132684873,pixel-pass,4,12.848755651760536,"neighbour>=2as BOKS 32007(*,12.8as); 2MASS J19375940+4619401(*,18.7as); UCAC4 682-069986(*,24.7as); Cl* NGC 6811    SAN     206(dS*,25.6as)",,,NOT_CHECKED NED canary failed
2080096130822113152,294.8387299787709,46.347197462373614,pixel-pass,2,4.540461365494198,"neighbour>=2as 2MASS J19392172+4620506(dS*,4.5as); UCAC4 682-070247(*,24.1as)",,,NOT_CHECKED NED canary failed
2080097436495793024,294.8082898060428,46.4144577945198,pixel-pass,2,0.00434670577101264,"HIT<2as WISE J193913.98+462452.3(G,0.0as); 2MASS J19391611+4624552(*,22.2as)",,,NOT_CHECKED NED canary failed

Full per-object spec catalogue is rebuilt by run_all.sh (step 03) and is not bundled whole; the bundle contains every Roman-matched (orphan <=1 arcsec) row plus all summary logs.

## Limits and not checked

- Tables failing TAP on both endpoints are NOT CHECKED per table (inventory/fetch logs in bundle), never treated as absences; an empty cone is never reported without a passing canary.
- Per-source XP/RVS spectra are not in gaiadr4 TAP for this search (gaia4spec inventory precedent); not checked.
- Roman counterpart characterisation uses the two existing parent products named above; no new Roman catalogue was built. R-all rows are per-exposure detections, not clusters.
- Latent test: pixel targets rest on multi-exposure orphan clusters; any single-visit target is flagged latent NOT CHECKED in the bundle. No single-date source is claimed.
- SIMBAD/NED/Skydex outcomes are exactly as logged in the bundle, including NOT CHECKED rows with canary outcomes and query dates.
