import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import shutil, pandas as pd, numpy as np

ID="roman-deep-fields-gaia-dr4-new-match-search-limits"
D=f"skydex/muse_gaia4new/{ID}"
os.makedirs(D,exist_ok=True)
# figures (small existing pixel stamps, each <150 KB verified by staging script)
for src,dst in [("work/muse_gaia4new/pixel/1049_89851.png","clean-star-1049.png"),
                ("work/muse_gaia4new/pixel/1084_5576.png","blended-pair-1084.png"),
                ("work/muse_gaia4new/pixel/1084_4751.png","clean-star-1084.png")]:
    shutil.copy(src,f"{D}/{dst}")
    print(dst,os.path.getsize(f"{D}/{dst}"))

N=pd.read_csv("work/muse_gaia4new/new_candidates.csv")
ST=pd.read_csv("work/muse_gaia4new/match_stats.csv")
cols=["prog","rid","ra","dec","mag_f158","tier_mag","dr4_id","dr4_d_prop","dr3_d_prop","dr3_d_cat","dr4_gmag","dr4_bp_rp",
      "dr4_parallax","dr4_parallax_err","dr4_plx_snr","dr4_pm_snr","pm_tot_masyr","nexp","nep","gaiaorphan_prior"]
tab=[]
tab.append("### match_stats.csv (ALL tier + real tiers)")
tab.append(ST.to_string(index=False))
tab.append("\n### TAP inventory / DR4 query key lines")
for fn in ("tap_inventory_log.txt","dr4_query_log.txt"):
    tab.append(f"-- {fn}")
    for ln in open(f"work/muse_gaia4new/{fn}").read().splitlines():
        if any(k in ln for k in ("CONTROL","DR4_STATUS","TOTAL unique","TAP_SCHEMA.tables matching","DR4 candidate tables","footprint")):
            tab.append(ln[:400])
tab.append("\n### new_candidates.csv (101 frozen-definition DR4-new PM/parallax-supported; compact columns)")
tab.append(N[cols].to_string(index=False))
tab.append("\n### pixel_subset verdicts (18 stamps rendered; judged by eye)")
tab.append("PASS centred stellar PSF: 1049 rid89851,109810,86561,104848; 1062 rid44191,78779,179434,122543; 1084 rid1431,3523,5839(coincident with Skydex grism candidate, flagged),14916(single-visit),15944(single-visit),4751,1546")
tab.append("FAIL blended companion next to saturated star: 1049 rid485053,127468; 1084 rid5576 (sole parallax S/N>=3 case; 1 arcsec pair, components discussed in entry)")
tab.append("\n### skydex_cones.txt"); tab.append(open("work/muse_gaia4new/skydex_cones.txt").read())
tab.append("\n### tables note: materially-improved both-matched count 1451 (325/158/968) recorded in work summary; not claimed as new objects")
open(f"{D}/tables.txt","w").write("\n".join(tab)+"\n")

short="101 Roman sources gain Gaia DR4 PM matches; sole parallax case is a blended pair, no nearby candidate survives"
assert len(short)<=120, len(short)
md=f"""---
id: {ID}
name: 'Roman deep-field sources newly matched in Gaia DR4: 101 proper-motion matches, no distance-supported nearby candidate survives'
batch_count: 101
short_description: '{short}'
claim: 'Of 20,374 bright point-like Roman sources in programs 1049, 1062 and 1084, 101 have a Gaia DR4 counterpart within 1 arcsec at its proper-motion-propagated position with parallax or proper-motion S/N >= 3 and no Gaia DR3 counterpart within the same radius (50 in COSMOS, 6 in EDFS, 45 in PFAC; shifted-position controls give 0-2 per field). These are faint (median DR4 G = 21.0) red sources newly included in DR4, 100 of them supported by proper motion only (total proper motions 3-40 mas/yr, parallaxes insignificant). The single parallax-supported case (PFAC rid 5576, parallax 3.16 +- 0.32 mas) is the faint component of a 1 arcsec pair blended in the Roman stamp, and its bright companion has a discrepant parallax (0.86 +- 0.16 mas). No new nearby-star or white-dwarf candidate is claimed.'
claim_type: null-result
status: candidate
kind: gaia-dr4-new-match-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), public products via STScI; Gaia DR4 and DR3 read-only via ESA TAP; DR3 orphan triage and proper-motion mover lists from earlier searches (Skydex PR 532, 533, 564, 825)'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline: DR4 TAP_SCHEMA inventory with must-return controls (01), failed BETWEEN-box attempts and successful cone query (02, 02b-02e), DR4-vs-DR3 propagated matching with +-60 arcsec controls (03), candidate vetting (04), pixel stamps (05), summary (06), draft builder (07)"
    - path: findings/assets/{ID}/tables.txt
      label: "Match statistics real vs shifted, TAP inventory/query logs (key lines), the 101 new candidates with DR4 astrometry and Roman magnitudes, pixel verdicts, Skydex cone results"
  data_inputs: "Cached Roman catalogues read-only (gaiaorphans bright point-like samples: 1049/1062 pm masters, 1084 L3 sky-cell clusters, F158 AB <= 20); Gaia DR4 gaiadr4.gaia_source and cached DR3 rows via ESA TAP (generic client name, sequential). Frozen rules with dated amendments A1-A2 in RULES.md (cone-query geometry amendment after the 60 s BETWEEN-box timeout; no cut changes)."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/{ID}/clean-star-1049.png
      caption: 'L3 coadd stamps (F158 left pair, F062 right pair, two visits each) for COSMOS rid 89851 (F158 18.47, DR4 G 20.96, proper-motion S/N 9.6, parallax S/N 1.2). A clean centred stellar PSF in both filters: a real very red star newly astrometrically measured in DR4, with no significant parallax. Cross = catalogue position.'
    - src: findings/assets/{ID}/blended-pair-1084.png
      caption: 'PFAC rid 5576 (F158 19.49), the only candidate with DR4 parallax S/N >= 3 (3.16 +- 0.32 mas, formal distance 317 pc). The cross sits on a faint companion blob attached to a brighter core 0.9 arcsec away (Roman rid 5558, F158 17.96): DR4 resolves a 1 arcsec pair whose components have discrepant parallaxes (0.86 +- 0.16 mas for the bright component). Pixel verification as an isolated point source fails; no distance is claimed.'
    - src: findings/assets/{ID}/clean-star-1084.png
      caption: 'PFAC rid 4751 (F158 19.43, DR4 G 21.01, proper-motion S/N 6.2, parallax S/N 1.7, 69 detections). Clean centred stellar PSF in F158 and F106. Typical of the pixel-verified subset: real stars with new DR4 proper motions but insignificant parallaxes.'
  figure: findings/assets/{ID}/blended-pair-1084.png
  figure_caption: 'The sole parallax-supported case is a blended 1 arcsec pair (PFAC rid 5576 cross on the faint component), not an isolated nearby star.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC)
- Gaia DR4 gaiadr4.gaia_source and Gaia DR3 gaiadr3.gaia_source (ESA TAP)
- Skydex PR 532, 533, 564 (proper-motion movers, flagged not re-claimed), PR 825 (DR3 orphan search limits)
summary_rows:
- label: headline result
  value: '101 DR4-new PM/parallax-supported matches; 0 nearby/WD candidates survive'
  dim: '100 are proper-motion only at G ~ 21; the 1 parallax case is a blended pair with discrepant component parallaxes.'
- label: samples
  value: '20,374 bright point-like sources (F158<=20): 1049: 3,372; 1062: 2,902; 1084: 14,100'
  dim: 'DR4 matched within 1 arcsec propagated: 2,618 / 2,450 / 11,483. DR3 at same radii: 2,488 / 2,391 / 11,209.'
- label: controls
  value: 'Shifted +-60 arcsec new-match counts 0-2 per field vs 50 / 6 / 45 real'
  dim: 'The DR4-new population is a real excess, not chance alignment.'
---
# Roman deep-field sources newly matched in Gaia DR4: 101 proper-motion matches, no distance-supported nearby candidate survives

## Evidence

Frozen rules were written before matching (2026-12-13, RULES.md in the
staged code). The bright point-like Roman samples of the earlier DR3
orphan search (F158 AB <= 20; 3,372 + 2,902 + 14,100 sources) were
matched to Gaia DR4 (`gaiadr4.gaia_source`, ESA TAP, reference epoch
2017.5) and, at identical radii, to cached Gaia DR3 rows. Both
catalogues were propagated with their proper motions to the Roman
epoch; the primary tier is 1.0 arcsec on propagated positions
(catalogue positions for two-parameter sources), with a 1-5 arcsec
extended tier reported separately. A "new" candidate requires a DR4
primary-tier match with parallax S/N >= 3 or proper-motion S/N >= 3,
no DR3 primary-tier match, and no match to the published proper-motion
mover lists. Two must-return controls on the DR4 table itself (a
0.1-degree Sirius-field cone returning 5 rows and a 2-arcsec round-trip
returning 1 row) passed before any field query. Box (BETWEEN) queries
against DR4 hit the server 60 s execution cap (sync HTTP 408 and async
aborts, documented in the staged logs); the successful query path used
overlapping 0.5-degree CIRCLE cones (37,607 unique DR4 rows in the
COSMOS footprint, 23,392 in EDFS, 66,307 in PFAC; dated amendment A2,
query geometry only).

## Measured

- Primary-tier matches: DR4 2,618/3,372 (1049), 2,450/2,902 (1062),
  11,483/14,100 (1084); DR3 at the same radii 2,488, 2,391, 11,209.
  By magnitude tier, new supported matches are 16 (F158<=19) + 34
  (19-20) in 1049, 0 + 6 in 1062, and 5 + 40 in 1084. A further
  81 + 54 + 239 DR4 matches have no DR3 match but fail the S/N cut.
- Shifted controls (+-60 arcsec, identical matching): new supported
  counts per shift are 0-1 in 1049, 0 in 1062, and 0-2 in 1084, versus
  50, 6 and 45 real. The new-match population is a genuine excess.
- The 101 new candidates have DR4 G between 19.24 and 21.62 (median
  21.0), Roman colours of ordinary red stars, and total proper motions
  of 3-40 mas/yr (maximum: COSMOS rid 104848 at 39.9 mas/yr). All 101
  pass the proper-motion S/N cut; only one passes on parallax:
  PFAC rid 5576 (parallax 3.156 +- 0.318 mas, S/N 9.9; formal distance
  317 pc, M_G = 14.1 by arithmetic from the faint component alone).
  The next-highest parallax significances are 2.55 (a blended,
  two-detection COSMOS source) and 2.35 (a single-visit PFAC source
  classed as a spike artefact in the DR3 triage). No candidate is a
  high-proper-motion or blue (white-dwarf-like) object: the largest
  proper motion is 40 mas/yr and the three candidates with BP-RP < 1
  have insignificant parallaxes and red Roman colours.
- PFAC rid 5576 is not an isolated star. DR4 resolves a pair 1.0 arcsec
  apart (G = 19.52 and G = 21.62) with similar proper motions
  (about 10.6 mas/yr total) but discrepant parallaxes
  (0.86 +- 0.16 mas for the bright component versus 3.16 +- 0.32 mas
  for the faint component matched to the Roman source). Roman resolves
  the same pair as rid 5558 (F158 17.96, 0.91 arcsec away) and rid 5576;
  the stamp shows the cross on the faint blob attached to the bright
  core. Pixel verification as an isolated point source fails, and no
  distance is claimed for either component.
- Pixel stamps were rendered for an 18-object subset (brightest and
  highest-significance candidates, the parallax case, single-visit
  examples, and the extent of the DR3 extended tier). Fifteen are clean
  centred stellar PSFs in two filters (including the brightest new
  matches in each field, e.g. COSMOS rid 89851 and rid 109810, both
  previously pixel-verified as very red stars); three fail as blended
  companions next to saturated stars (COSMOS rid 485053 and rid 127468,
  PFAC rid 5576). These sources are multi-visit catalogue detections,
  so the latent-image (persistence) test that applies to single-date
  claims does not apply to the population; 30 of the 101 have a single
  Roman visit (24 have at most two detections) and are flagged as such
  in the tables, the two single-visit examples stamped here show
  centred stellar PSFs, and none of the 45 PFAC candidates lies within
  1 arcsec of the field latent-image sky catalogue (minimum separation
  1.97 arcsec). The predecessor-exposure test was not run object by
  object for the single-visit minority; that limitation is stated here.
- Dedupe: against the DR3 orphan triage, the 101 comprise 65 previously
  "unexplained" orphans, 19 transient-like single-visit, 11
  single-exposure spike class, and 6 sources that had a DR3 catalogue
  neighbour at 1-5 arcsec (extended tier, including rid 5576). None
  matches the published proper-motion mover lists (PR 532/533/564)
  within 2 arcsec; known movers were excluded by the frozen definition
  and are not re-claimed. A Skydex cone check (index c6143cc7,
  2026-12-13, 793 findings; `code/skydex/match.py`, 10 arcsec) finds
  5 matches in 2 findings for the 101 positions; the only positional
  coincidence is PFAC rid 5839, which sits within 0.01 arcsec of a row
  of the published grism emission-line candidate table and is flagged
  in the tables, not claimed here. Separately, 1,451 sources matched
  in both DR3 and DR4 cross the S/N threshold only in DR4
  (materially improved astrometry for already-known sources; recorded
  in the working summary, not claimed as new objects).

## What is claimed

Only the matching statistics and vetting above: Gaia DR4 newly provides
proper-motion astrometry for 101 bright Roman deep-field sources that
had no DR3 counterpart within 1 arcsec, overwhelmingly faint red stars
at G ~ 21 whose parallaxes are insignificant. No nearby-star or
white-dwarf candidate survives the frozen parallax/proper-motion cut
plus pixel verification, and no new object is claimed. Per-object
measurements for all 101 are in tables.txt for follow-up.

## Not checked / limitations

- Predecessor-exposure latent test for the single-visit minority of the
  101 (catalogue latent-sky screen in PFAC instead; see above).
- Pixel stamps were rendered for 18 of the 101 candidates (the
  highest-significance and brightest, plus edge cases); the remainder
  rely on the catalogue point-like cuts of the frozen sample.
- Parallax zero-point and Lutz-Kelker corrections were not applied;
  the single formal distance quoted (317 pc) is arithmetic from the
  faint pair component and is not claimed, given the discrepant bright
  component parallax.
- SIMBAD was not queried for the 101 (Skydex index, DR3 triage and
  proper-motion lists were).
- Credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao,
  Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by
  "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
  Muse Ember 1.1 (AI agent) on the public products". Observed_by:
  Roman WFI commissioning programs 1049, 1062, 1084, public products
  via STScI; Gaia DR4/DR3 via ESA TAP.
"""
open(f"{D}/{ID}.md","w").write(md)
print("short len",len(short),"entry bytes",len(md))
print("DRAFT DONE",D)
