---
id: roman-gaia-dr4-nss-ecliptic-census
name: 'Gaia DR4 NSS orbital systems in the Roman ecliptic programs 1020/1083 footprints: per-system disposition census'
batch_count: 1299
short_description: 'Gaia DR4 NSS orbital x Roman ecliptic 1020/1083: 1299 systems dispositioned, 412 matched at 1 arcsec'
claim: 'Gaia DR4 NSS orbital tables (nss_two_body_orbit/_supp, nss_multiple_orbits/_supp box-fetched per subfield; bh_two_body_orbit 126 and exoplanet candidates joined 9586 reused read-only from the muse_gaia4nss cache, controls PASS) for Roman ecliptic programs 1020 (19 fields) + 1083 (Orion + 303 stare), propagated 2017.5 -> per-subfield Roman epochs and matched at 1.0 arcsec to the on-disk Roman quality samples (stationary hosts only; SSO/movers excluded). EXO: 3 in-box rows, 0 matched (shifts RA+60 0 / RA-60 0 / Dec+60 0 / Dec-60 0), 3 NO_COUNTERPART, 0 OUTSIDE_BOX_PROPAGATED NSS2: 1271 in-box rows, 409 matched (shifts RA+60 20 / RA-60 26 / Dec+60 33 / Dec-60 37), 862 NO_COUNTERPART, 0 OUTSIDE_BOX_PROPAGATED NSS2S: 16 in-box rows, 1 matched (shifts RA+60 0 / RA-60 0 / Dec+60 1 / Dec-60 0), 15 NO_COUNTERPART, 0 OUTSIDE_BOX_PROPAGATED NSSM: 7 in-box rows, 2 matched (shifts RA+60 0 / RA-60 0 / Dec+60 0 / Dec-60 0), 5 NO_COUNTERPART, 0 OUTSIDE_BOX_PROPAGATED NSSMS: 2 in-box rows, 0 matched (shifts RA+60 0 / RA-60 0 / Dec+60 0 / Dec-60 0), 2 NO_COUNTERPART, 0 OUTSIDE_BOX_PROPAGATED. Planted recovery 20/20. Skydex 2-arcsec hits on matched unique sources: 8; SIMBAD fresh 10-arcsec cones (<=2 arcsec hit) on 40 ranked finalists, canary PASS. DR4 types/periods are catalogue values; no orbit re-derived and no new object claimed (NSS/BH/EXO systems are known Gaia catalogue systems; the measurement is their Roman disposition/characterization).'
claim_type: null-result
status: candidate
kind: gaia-dr4-nss-ecliptic-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1020 and 1083 (ecliptic stare / Orion mosaic), public products via STScI; Gaia DR4 read-only via ESA TAP (gea.esac.esa.int)'
reproduce:
  command: "sh findings/code/roman-gaia-dr4-nss-ecliptic-census/run_all.sh"
  files:
    - path: findings/code/roman-gaia-dr4-nss-ecliptic-census/run_all.sh
      label: "Gated pipeline: audit/coverage (00), TAP box fetch + BH/EXO reuse (01), canary round-trips (02), planted test + propagated matching + shifted controls (03), Skydex cones + SIMBAD fresh finalist cones (04), figures (05), entry build (06)"
    - path: findings/code/roman-gaia-dr4-nss-ecliptic-census/00_audit.py
      label: "Footprint boxes and coverage from on-disk exposure indices; novelty grep audit"
    - path: findings/code/roman-gaia-dr4-nss-ecliptic-census/01_fetch.py
      label: "ESA TAP box fetch NSS2 (0.5 deg Dec strips) / NSS2S / NSSM / NSSMS per subfield; BH/EXO reused from muse_gaia4nss cache"
    - path: findings/code/roman-gaia-dr4-nss-ecliptic-census/02_canary.py
      label: "2-arcsec 1=CONTAINS cone round-trip canaries per new table"
    - path: findings/code/roman-gaia-dr4-nss-ecliptic-census/03_match.py
      label: "Planted synthetic recovery, PM propagation 2017.5 to Roman epoch, 1-arcsec matching, shifted controls, per-row verdicts"
    - path: findings/code/roman-gaia-dr4-nss-ecliptic-census/04_simbad_skydex.py
      label: "Skydex local 2-arcsec cones on all matched unique sources; SIMBAD fresh cones on ranked finalists (cap 40)"
    - path: findings/code/roman-gaia-dr4-nss-ecliptic-census/05_fig.py
      label: "Sky map / real-vs-shifted / separation and mag-period figures"
    - path: findings/code/roman-gaia-dr4-nss-ecliptic-census/06_make_entry.py
      label: "This entry and tables.txt bundle build (dynamic counts)"
    - path: findings/code/roman-gaia-dr4-nss-ecliptic-census/RULES.md
      label: "Frozen rules dated 2026-12-13 before any NSS box count for 1020/1083"
    - path: findings/code/roman-gaia-dr4-nss-ecliptic-census/HANDOFF.md
      label: "Agent handoff: gates, failures and not-checked items"
    - path: findings/assets/roman-gaia-dr4-nss-ecliptic-census/tables.txt
      label: "Per-list/per-field verdict counts, real-vs-shifted controls, coverage, finalist SIMBAD table, all BH/EXO/NSSM/NSSMS rows, NSS2 matched excerpt"
    - path: findings/assets/roman-gaia-dr4-nss-ecliptic-census/fig_main.png
      label: "Sky map by verdict, real vs shifted counts, matched separation histogram"
    - path: findings/assets/roman-gaia-dr4-nss-ecliptic-census/fig_magperiod.png
      label: "Matched rows: Roman best-filter AB vs Gaia log period"
  data_inputs: "Gaia DR4 via ESA TAP sync (sequential, generic client name sky-eclipticnss/1.0, 180 s per attempt x3 for box strips; BH 126 and EXO joined 9586 reused read-only from muse_gaia4nss cached raw lists with sha provenance in tables). Roman characterization from on-disk quality samples built by muse_gaiadr4ecliptic (work/muse_gaiadr4ecliptic/roman/sample_*.parquet: 1020 ucd masters snmax>=10 n>=3; 1083 Orion irvar master; 1083 303 12-exposure subset) read-only; coverage from data/index/exposures_1020.csv, work/irvar/l4/orion_index.csv and work/trapezium/l2_index_1083.csv. SIMBAD via SIMBAD TAP (fresh cones, canary-gated). No pixel claim: catalogue-level census."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/roman-gaia-dr4-nss-ecliptic-census/fig_magperiod.png
  figure: findings/assets/roman-gaia-dr4-nss-ecliptic-census/fig_main.png
  figure_caption: 'Left: subfield boxes and in-box NSS rows by verdict (all-RA projection). Centre: real vs +-60 arcsec shifted match counts per list. Right: propagated separation histogram with 0.3/1.0 arcsec lines.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Gaia DR4 NSS ecliptic census 2026-12-13 (programs 1020/1083)
- Gaia DR4 gaiadr4.nss_two_body_orbit, gaiadr4.nss_two_body_orbit_supp, gaiadr4.nss_multiple_orbits, gaiadr4.nss_multiple_orbits_supp, gaiadr4.bh_two_body_orbit, gaiadr4.gaia_exoplanet_candidates via ESA TAP
summary_rows:
- label: headline result
  value: 'Gaia DR4 NSS orbital x Roman ecliptic 1020/1083: 1299 systems dispositioned, 412 matched at 1 arcsec'
  dim: 'Per-system verdicts in tables.txt; full disposition rebuilt by run_all.sh.'
- label: planted test
  value: '20/20 synthetic rows recovered within 1 arcsec (correct Roman row)'
  dim: 'Matching code path identical for planted and real rows.'
---
# Gaia DR4 NSS orbital systems in Roman ecliptic 1020/1083: per-system disposition census

## Headline verdict table

Counts per NSS list (in-box rows, matched <=1 arcsec after PM propagation,
NO_COUNTERPART, OUTSIDE_BOX_PROPAGATED; shifts are +-60 arcsec controls; see
tables.txt for the full per-field breakdown and every BH/EXO/NSSM/NSSMS row):

| list   |   n_rows |   n_unique |   matched |   matched_unique |   no_counterpart |   outside |   tierC |   median_sep_matched |   match03 |   pointlike |   characterized |   mover_excl |   ecliptic_overlap |
|:-------|---------:|-----------:|----------:|-----------------:|-----------------:|----------:|--------:|---------------------:|----------:|------------:|----------------:|-------------:|-------------------:|
| EXO    |        3 |          3 |         0 |                0 |                3 |         0 |       1 |         nan          |         0 |           0 |               0 |            0 |                  0 |
| NSS2   |     1271 |       1271 |       409 |              409 |              862 |         0 |       0 |           0.00625676 |       394 |         341 |             409 |            0 |                 12 |
| NSS2S  |       16 |         16 |         1 |                1 |               15 |         0 |       0 |           0.594238   |         0 |           0 |               1 |            0 |                  0 |
| NSSM   |        7 |          7 |         2 |                2 |                5 |         0 |       0 |           0.0099366  |         2 |           1 |               2 |            0 |                  0 |
| NSSMS  |        2 |          2 |         0 |                0 |                2 |         0 |       0 |         nan          |         0 |           0 |               0 |            0 |                  0 |

Verdict x list (final, after SIMBAD suffixes on finalists):

| list   |   MATCHED |   MATCHED_KNOWN_SIMBAD |   MATCHED_SIMBAD_NO_HIT |   NO_COUNTERPART |   NO_COUNTERPART_KNOWN_SIMBAD |   NO_COUNTERPART_SIMBAD_NO_HIT |
|:-------|----------:|-----------------------:|------------------------:|-----------------:|------------------------------:|-------------------------------:|
| EXO    |         0 |                      0 |                       0 |                0 |                             1 |                              2 |
| NSS2   |       373 |                     21 |                      15 |              860 |                             0 |                              2 |
| NSS2S  |         0 |                      1 |                       0 |               14 |                             1 |                              0 |
| NSSM   |         2 |                      0 |                       0 |                5 |                             0 |                              0 |
| NSSMS  |         0 |                      0 |                       0 |                2 |                             0 |                              0 |

## Evidence

Rules frozen 2026-12-13 in RULES.md before any NSS box/cone count for 1020/1083
(sha recorded in HANDOFF). Dedup: muse_gaiadr4ecliptic covers the stationary
DR4 gaia_source/vari census (A/B/C) in the same footprints — this entry is the
NSS-orbital remainder and flags per-row overlap with its headline IDs; muse_gaia4nss
(deep fields), muse_kepnss4 (Kepler), muse_gaiadr4bulgenss (bulge) and
muse_gaiadr4nsslmc (LMC) are disjoint footprints. SSO/movers excluded: mover
exclusion vs gaiadr4sso tracklets propagated to each subfield epoch (flag in
tables/disposition; NOT CHECKED if the tracklet file were absent at run time).
BH/EXO global lists reused read-only from the muse_gaia4nss cache (controls PASS
there: BH TOP-1 by-id+cone with 1=CONTAINS, EXO/NSS 2-arcsec round-trips);
NSS2/NSS2S/NSSM/NSSMS box-fetched per subfield (RULES sec2; failed strips, if any,
are NOT CHECKED cells in tables.txt fetch summary). Post-fetch canaries: {"nss2": {"status": "PASS", "source_id": "6335417064745140608", "n": 1}, "nss2s": {"status": "PASS", "source_id": "624405888841096576", "n": 1}, "nssm": {"status": "PASS", "source_id": "4426681337242696704", "n": 1}, "nssms": {"status": "PASS", "source_id": "6585637564443580800", "n": 1}}.
Planted test: 20/20 synthetic rows at known Roman
positions recovered within 1 arcsec through the identical propagate+match path.

## Measured

See claim and tables.txt. Roman characterization is catalogue-level from the
sibling quality samples (best-filter AB, snmax, ndet, ext_best; point-like =
ext_best<=0.5 descriptive; AB<17 saturation-risk flag). No Roman colour is
available in these samples and none is claimed. SIMBAD fresh cones were run for
40 ranked finalists (cap 40, rank order frozen in RULES sec6; canary
Algol-field PASS):
hits <=2 arcsec suffix the verdict _KNOWN_SIMBAD with the SIMBAD type verbatim in
tables.txt; all other rows are SIMBAD_NOT_CHECKED by the frozen cap, never
empty-as-absent. Skydex local 2-arcsec cones cover every matched unique source
(index version in the 04 log/tables).

## What is claimed

A per-system disposition census for programs 1020/1083 only. No new object, orbit
or black-hole claim; DR4 solution types, periods and classes are inherited
catalogue fields quoted as such. NSS/BH/EXO systems are known Gaia catalogue
systems by construction; the measurement is their Roman counterpart
characterization and disposition in these footprints, with shifted-cone chance
rates beside every real count.

## Not checked / limitations

- rvs_two_body_orbit (no coordinates; by-source_id overlap not run) NOT CHECKED.
- nss_masses annotation not used; NSS systems whose only orbital table is RVS/acceleration/resolved-pair are outside this census (RULES sec2 OUT list).
- Pixel stamps not done (catalogue census; no claim rests on pixels). Latent/persistence test inapplicable: multi-epoch master samples, no single-exposure claim.
- 1083 303 characterization rests on the sibling 12-of-120-exposure subset sample; sources missed by that subset linkage are NOT CHECKED there.
- SIMBAD only for the 40 frozen-cap finalists; NED/VSX/TNS not queried.
- Credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
