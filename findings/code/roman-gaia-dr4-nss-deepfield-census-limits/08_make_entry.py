import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Build the scoped census/limits Skydex draft (frozen outcome: no BH/EXO flagged rows;
# NSS rows reported as a characterization census). Writes entry md + tables.txt + copies
# 2 pixel PNGs into skydex/muse_gaia4nss/<id>/.
import pandas as pd, shutil, os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaia4nss"); ID="roman-gaia-dr4-nss-deepfield-census-limits"
S=os.path.join(ROOT,"skydex/muse_gaia4nss",ID); os.makedirs(S,exist_ok=True)
M=pd.read_csv(os.path.join(W,"matches_all.csv")); ST=pd.read_csv(os.path.join(W,"match_stats.csv"))
short="Gaia DR4 BH (0), exoplanet (0), NSS counterparts in 1049/1062/1084: 195 rows characterized, 82 first"
assert len(short)<=120, len(short)
# tables.txt bundle
parts=[]
parts.append("### match_stats.csv (real vs +-60 arcsec shifted, per list/field)\n"+ST.to_string(index=False))
parts.append("### diagnostics.txt\n"+open(os.path.join(W,"diagnostics.txt")).read())
parts.append("### skydex_cones_flagged.csv (2 arcsec, index c6143cc7 2026-12-13)\n"+open(os.path.join(W,"skydex_cones_flagged.csv")).read())
parts.append("### pixel_log.csv\n"+open(os.path.join(W,"pixel_log.csv")).read())
F=M[M.characterized&M.pointlike].copy()
parts.append("### flagged_rows_characterized_pointlike (86 rows / 85 sources; source_id,field,roman_rid,mag_f158,sep)\n"+
             F[["source_id","field","roman_rid","mag_f158","mag_f062","mag_f106","sep_arcsec","nep"]].to_string(index=False))
parts.append("### all_matched_rows (195 rows / 183 unique sources)\n"+
             M[["list","field","source_id","roman_rid","tier","sep_arcsec","mag_f158","characterized","pointlike"]].to_string(index=False))
open(os.path.join(S,"tables.txt"),"w").write("\n\n".join(parts)+"\n")
for f in ["sid4829790543688453504_1062.png","sid1652330444837599360_1084.png"]:
    shutil.copy(os.path.join(W,"pixel",f),os.path.join(S,f))
md=f'''---
id: {ID}
name: 'Gaia DR4 NSS, black-hole-candidate and exoplanet-candidate lists in the Roman deep fields 1049/1062/1084: counterpart census'
batch_count: 195
short_description: '{short}'
claim: 'The three Gaia DR4 lists the Skydex validator queries were fetched from ESA TAP with must-return controls (bh_two_body_orbit 126 rows, gaia_exoplanet_candidates 9,595 rows, NSS two-body/supp/multiple orbits 5,901,111 / 37,603 / 16,681 rows in the full tables) and cross-matched, with proper-motion propagation from the DR4 epoch 2017.5 to each field Roman epoch, against the cached Roman master catalogues of programs 1049, 1062 and 1084 at 1.0 arcsec. No DR4 black-hole candidate (126) and no DR4 exoplanet candidate (9,595) falls in any of the three footprints with a Roman counterpart: the BH list has 0 rows in the footprint boxes, and the single exoplanet candidate in a box (Gaia-ASOI-00604, G=12.73, in 1084) has no Roman master counterpart (nearest master source 34.9 arcsec). NSS two-body orbits match 30/62 (1049), 34/59 (1062) and 130/217 (1084) in-box rows at a median propagated separation of 6.5-10.7 mas, against 7-10, 7-9 and 28-40 matches per +-60 arcsec shift; the supplementary and multiple-orbit tables contribute 0 matched rows in 1049/1062 and one marginal 0.49 arcsec alignment in 1084 that is not a credible counterpart. All 195 matched rows (183 unique Gaia sources) are characterized here with Roman multi-filter magnitudes (median F158 AB 14.6-14.8) and sizes; 86 rows (85 sources) pass the frozen point-like cuts, of which 3 sources already have Skydex entries, leaving 82 NSS sources with a first Roman characterization in these fields. DR4 classifications are quoted as catalogue values only; no orbit is re-derived and no new object is claimed.'
claim_type: null-result
status: candidate
kind: gaia-dr4-nss-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), public products via STScI; Gaia DR4 read-only via ESA TAP (gea.esac.esa.int)'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline: footprint audit (00), TAP inventory (01), must-return controls (02), list fetch (03), propagated matching with shifted controls (04), diagnostics (05), Skydex cones (06), pixel stamps (07), entry build (08)"
    - path: findings/assets/{ID}/tables.txt
      label: "Match statistics real vs shifted per list/field, diagnostics, Skydex cone hits, pixel log, flagged and all matched rows"
  data_inputs: "Gaia DR4 via ESA TAP sync, generic client name, sequential requests, stated timeouts (120 s per attempt for inventory/controls/small lists, 180 s for NSS box queries, 3 attempts each). Roman characterization from cached master catalogues read-only: work/pm/cosmos/roman_master.parquet (1049), work/pm/edfs1062/roman_master.parquet (1062), work/ucd/p1084_p00/master.parquet (1084); pixel stamps from L3 sky-cell coadds via HTTP range reads. Frozen rules dated 2026-12-13 in work/muse_gaia4nss/RULES.md (in staged code as RULES.md), incl. amendment A1 (characterization S/N conformance fix)."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/{ID}/sid4829790543688453504_1062.png
      caption: 'L3 coadd stamps (F158 pair, F062 pair, two visits) for the brightest pixel-checked flagged NSS source in 1062: Gaia DR4 source 4829790543688453504 (NSS two-body orbit, period 1070.3 d in the DR4 table), Roman rid 48826, F158 AB 14.13, propagated separation 0.0004 arcsec. A saturated point source at the cross in every panel.'
    - src: findings/assets/{ID}/sid1652330444837599360_1084.png
      caption: 'L3 coadd stamps (F158, F106 x2 visits) for Gaia DR4 source 1652330444837599360 in 1084 (period 635.7 d), Roman rid 1709628, F158 AB 14.27, separation 0.0029 arcsec. Saturated point source at the cross.'
  figure: findings/assets/{ID}/sid4829790543688453504_1062.png
  figure_caption: 'Pixel-verified brightest flagged NSS counterpart (1062): saturated stellar PSF in F158 and F062 coadds of two visits.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Gaia DR4 NSS deep-field census 2026-12-13 (programs 1049/1062/1084)
- Gaia DR4 gaiadr4.bh_two_body_orbit (126), gaiadr4.gaia_exoplanet_candidates (9,595), gaiadr4.nss_two_body_orbit (5,901,111), gaiadr4.nss_two_body_orbit_supp (37,603), gaiadr4.nss_multiple_orbits (16,681) via ESA TAP
summary_rows:
- label: headline result
  value: 'BH 0/126 and exoplanet 0/9,595 in footprints with counterparts; NSS two-body 194 matched rows characterized'
  dim: 'One bright exoplanet candidate (Gaia-ASOI-00604) sits in the 1084 box with no Roman master counterpart (nearest 34.9 arcsec).'
- label: real vs shifted (NSS two-body)
  value: '1049: 30 real vs 7-10/shift; 1062: 34 vs 7-9; 1084: 130 vs 28-40 (in-box rows 62/59/217)'
  dim: 'Median propagated separation 6.5-10.7 mas; shifted rates measure chance alignment density in very deep masters.'
- label: characterized subset
  value: '195/195 matched rows characterized (183 unique sources); 86 rows point-like; 82 sources first Roman characterization after Skydex cone check'
  dim: '3 point-like sources already have Skydex entries (dark-remnant and PFAC T-dwarf tables) and are excluded from the first-characterization count.'
---

# Gaia DR4 NSS, black-hole and exoplanet candidates in Roman deep fields 1049/1062/1084: counterpart census

## Evidence

The lists matched here are exactly the tables the Skydex validator queries when
vetting a finding: `gaiadr4.bh_two_body_orbit` (126 rows),
`gaiadr4.gaia_exoplanet_candidates` (9,595 rows; positions joined from
`gaiadr4.gaia_source`, 9,586 rows returned by the join) and the DR4 NSS orbit
tables (`nss_two_body_orbit` 5,901,111 rows, `nss_two_body_orbit_supp` 37,603,
`nss_multiple_orbits` 16,681; `nss_masses` has no coordinates and was not matched).
Prior validator runs recorded TAP read timeouts on some of these tables
(UNAVAILABLE advisories); this run used stated budgets (120 s per attempt for
inventory/controls, 180 s for NSS box queries, 3 attempts, one request at a time,
generic client name) and every query succeeded within budget (a few HTTP 503
responses recovered on retry). Must-return controls passed before any empty
result was trusted: the TOP-1 black-hole row (Gaia-BHOI-044) by source_id and by
0.02-degree cone, TOP-1 exoplanet and NSS rows by 2-arcsec cone round-trips, and
the Skydex mass-gap BH pair as a documented negative (it lies outside
`bh_two_body_orbit` by its own entry). DR4 catalogue epoch is 2017.5
(`gaiadr4.gaia_source.ref_epoch`, verified on a 2,000-row sample); Gaia positions
were propagated with each table pmra/pmdec to the Roman epoch (field medians
2026.86 / 2026.76 / 2026.85 for 1049 / 1062 / 1084) and matched to the nearest
cached Roman master-catalogue row within 1.0 arcsec. Rules (boxes, radii,
characterization and novelty criteria) were frozen in RULES.md dated
2026-12-13T05:30Z before any box fetch or matching; one dated amendment (A1)
conforms the characterization S/N test to the frozen text.

## Measured

- Per-list footprint counts (in-box = propagated position inside the frozen
  footprint box; matched = nearest Roman master row <=1.0 arcsec):
  BH 0 in box in all three fields (0 matched). Exoplanet candidates 0 / 0 / 1
  in box (1049 / 1062 / 1084), 0 matched: the one in-box row is Gaia-ASOI-00604
  (source 1652239872566901888, G = 12.73, parallax 5.82 mas) whose nearest Roman
  master source is 34.9 arcsec away, so it has no counterpart in the cached
  1084 master catalogue (a bright saturated star absent from that master; it is
  not characterized here). NSS two-body: 62 / 59 / 217 in box, 30 / 34 / 130
  matched rows (28 / 33 / 122 unique sources; 12 sources carry two solution
  rows). NSS two-body supp: 0 / 1 / 0 in box, 0 matched (the 1062 row nearest
  Roman source is 840 arcsec away, outside the filled tiles). NSS multiple
  orbits: 0 / 0 / 1 in box, 1 matched at 0.49 arcsec in 1084 — that row
  (source 1651970629656922240) is extended (ext = 1.0), single-visit, its
  unpropagated separation (0.16 arcsec) is smaller than its propagated one, and
  Dec-shifted controls match equally well; it is not a credible counterpart and
  is excluded from the characterized census counts beyond its single row.
- Real vs shifted controls (+-60 arcsec in RA/Dec on propagated positions,
  identical matching): NSS two-body 1049: 30 real vs 9 / 10 / 7 / 9 per shift;
  1062: 34 vs 7 / 9 / 9 / 7; 1084: 130 vs 28 / 40 / 31 / 36. BH and exoplanet
  shifts are 0 (no in-box rows in 1049/1062; the single 1084 exoplanet row
  matches at no shift). The NSS excess over shifts, and median propagated
  separations of 0.011 / 0.007 / 0.007 arcsec, show the matched rows are the
  Gaia sources themselves, not chance alignments; the 75th-percentile
  separation is ~0.03 arcsec with a tail to the 1-arcsec cut.
- Unmatched in-box NSS two-body rows (32 / 25 / 87): nearest Roman master
  distances have medians of 290 / 539 / 240 arcsec (mostly box area outside the
  filled tiles, or sources absent from the masters) with a minority at
  1-5 arcsec (19% / 4% / 14%), consistent with blends or faint companions at
  the cut edge. No cut was widened.
- Characterization: all 195 matched rows (183 unique sources) have Roman
  multi-filter AB magnitudes, sharpness/extent/size from the masters in
  tables.txt (per-filter values in the staged work products). NSS two-body
  F158 magnitudes: median 14.57 (range 13.4-15.7, n=24 with F158 in 1049),
  14.59 (12.5-16.3, n=30 in 1062), 14.81 (11.6-18.8, n=99 in 1084); the rest
  have F062/F106/F184 detections only. 86 rows (85 sources) pass the frozen
  point-like cuts (ext and sharpness); the dominant failure is ext = 1.0 for
  bright saturated stars, so the point-like subset is biased to the less
  saturated rows by construction.
- Skydex index cones (match.py, index c6143cc7 2026-12-13, 2 arcsec) on the 86
  point-like rows: 3 sources already have published Skydex entries —
  4829970416919005824 (1062; roman-dark-remnant-4829970416919005824 and
  roman-gaia-dr4-dormant-bh-remnant-candidates) and 1652341813615032064,
  1652358929060760704 (1084; roman-pfac-t-dwarf-candidates tables). Excluding
  those, 82 unique NSS two-body sources are point-like Roman counterparts with
  no prior entry in the index: first Roman characterizations (magnitudes,
  colours and sizes) for DR4 NSS systems in these fields, not new objects —
  their DR4 classifications (periods 32-2,400 d in the pixel-checked subset)
  are quoted from the table as catalogue values.
- Pixel check (frozen subset: 6 brightest flagged NSS rows): all 6 rendered
  from L3 coadds; each shows a saturated point source at the catalogue position
  in every F158/F062/F106 panel (peak within ~1-3 px of centre; one secondary
  panel peaks 5 px off on a neighbour). Two stamps are attached. Four of the
  six have nep >= 2 across visits; the two nep = 1 sources are bright
  (AB ~14) Gaia-known stars matched at 2.5-3.2 mas, for which a persistence
  latent (which would be ~10^-4 of a bright star flux) cannot explain the
  detection — the predecessor-exposure latent test was therefore not run and
  is recorded as not checked rather than passed (multi-visit sources: latent
  inapplicable as stated).

## What is claimed

A matching-statistics census only: in programs 1049, 1062 and 1084 there is no
DR4 black-hole candidate and no DR4 exoplanet candidate with a Roman catalogue
counterpart (one bright exoplanet candidate falls in the 1084 box outside the
cached master), while 183 unique DR4 NSS-orbit sources (194 two-body solution
rows + 1 marginal multiple-orbit row) have Roman counterparts, all characterized
with multi-filter magnitudes here and 82 of them point-like with no prior Skydex
entry. No new object, orbit or black-hole claim is made; DR4 types, periods and
masses are inherited catalogue fields, quoted as such, and no orbital parameter
beyond those fields is asserted.

## Not checked / limitations

- SIMBAD was not queried: no BH/exoplanet finalist exists to check, and the census
  rows' classifications rest on the DR4 tables alone (recorded not checked).
- The single in-box exoplanet candidate in 1084 (Gaia-ASOI-00604) was not
  pixel-characterized: the frozen characterization requires a master-catalogue
  counterpart, and it has none within 34.9 arcsec in the cached master.
- Latent predecessor-exposure test not run for the two single-visit (nep = 1)
  pixel exemplars (justification above); no single-visit source is claimed.
- NSS `nss_masses` (no coordinates) was not matched; masses quoted for any row
  would come only from the matched tables fields already fetched.
- Box corners outside filled Roman tiles are counted as in-box for the Gaia
  denominator; the unmatched-row decomposition above separates that effect
  from faint/absent counterparts only statistically.
- Credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
  and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao
  and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on
  the public products". Observed_by: Roman WFI commissioning programs 1049,
  1062, 1084 public products via STScI; Gaia DR4 via ESA TAP.
'''
open(os.path.join(S,ID+".md"),"w").write(md)
print("wrote",ID,"short len",len(short),"entry bytes",len(md))
