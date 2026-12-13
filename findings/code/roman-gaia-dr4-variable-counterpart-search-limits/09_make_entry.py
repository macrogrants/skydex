import os, shutil
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
ID="roman-gaia-dr4-variable-counterpart-search-limits"
S=os.path.join(ROOT,"skydex/muse_gaia4var",ID); os.makedirs(os.path.join(S,"assets"),exist_ok=True); os.makedirs(os.path.join(S,"code"),exist_ok=True)
W=os.path.join(ROOT,"work/muse_gaia4var"); OUT=os.path.join(W,"results")
shutil.copy(os.path.join(W,"figs/match_and_tierA.png"),os.path.join(S,"assets/match_and_tierA.png"))
tables=[]
def add(p):
    try: tables.append("### "+os.path.basename(p)+"\n"+open(p).read())
    except Exception as e: tables.append(f"### {os.path.basename(p)} (unavailable {e!r})")
for f in ["summary_tables.txt","dedupe_audit.txt","vet_screenobj.txt","pixel_tierB_top.csv","match_stats.csv","tierA_summary.csv"]:
    # summary_tables contains the full TierB passer dump; truncate that section for the bundle
    p=os.path.join(OUT,f)
    if f=="summary_tables.txt" and os.path.exists(p):
        txt=open(p).read().split("TierB real passers")[0]
        tables.append("### summary_tables.txt (TierB per-cell passer dump omitted; counts retained, full table rebuilt by 06_summary.py)\n"+txt)
    else: add(p)
add(os.path.join(W,"raw/query_log.txt")) if False else None
# append inventory control lines (compact)
inv=open(os.path.join(W,"raw/inventory_log.txt")).read().splitlines()
tables.append("### inventory controls (raw/inventory_log.txt, control lines)\n"+"\n".join(l for l in inv if "CONTROL" in l or "SCHEMA" in l or "INVENTORY" in l)+"\n")
open(os.path.join(S,"code/tables.txt"),"w").write("\n".join(tables)+"\n")
entry=f"""---
id: {ID}
name: 'Gaia DR4 variables in Roman deep fields 1049/1062/1084: counterparts, novelty dedupe and Roman variability tests'
short_description: 'DR4 vari matches 520/529/1865 vs shifted <=71; no novel DR4 variable survives Roman verification'
claim: 'Measurement and limits entry; no new variable is claimed. Gaia DR4 vari_summary rows were retrieved from ESA TAP (queried 2026-12-13, must-return controls passed) in superset boxes around Roman programs 1049 (COSMOS, 3322 rows), 1062 (EDFS, 3649) and 1084 (PFAC, 7526), with vari_classifier_result and the rrlyrae/cepheid/eclipsing/long-period/short-timescale/rotation period tables plus flaring/YSO/AGN/pms-oscillator presence fetched by source_id for every vari_summary flag-positive row (zero failed tables). After proper-motion propagation from the DR4 epoch 2017.5 to each field Roman epoch, primary matches within 0.3 arcsec number 520/529/1865, against shifted-position controls of at most 29/37/71 at 10 arcsec and 20/18/66 at 60 arcsec. Dedupe against on-disk DR3-era lists and the Skydex index leaves 487/454/1620 novel-DR4 primary matches (1049 has no on-disk DR3 vari list, so its DR3 dedupe is not checked beyond Skydex). Roman verification then removes every novel candidate: in 1084 the deepvar-method expanded census finds 449 searchable matched stars with one screen pass, and that object fails per-filter replication and blend checks; fixed-period and period tiers pass zero. Visit-coadd (Tier B) passes are shown by per-exposure catalogue scatter and by L2 pixel aperture fluxes (catalogue ratios 5.36 and 3.06 against pixel ratios 0.98 and 1.00) to be tile systematics, not source variability, and are not promoted. Classifications quoted are Gaia DR4 classifications, inherited and stated as such; nothing is reported to VSX.'
claim_type: measurement
status: candidate
kind: roman-gaia-dr4-variable-counterpart-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/match_and_tierA.png
  figure_caption: 'Left: DR4-to-Roman primary matches (also shifted controls) per field. Right: 1084 Tier A Lomb-Scargle plane (real vs shifted); the single screen passer is rejected in the text.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049 COSMOS, 1062 EDFS and 1084 PFAC deep fields
- Gaia DR4 gaia_source, vari_summary, vari_classifier_result and period/presence vari tables via ESA TAP, queried 2026-12-13
summary_rows:
- label: 'DR4 primary matches (0.3 arcsec, PM-propagated)'
  value: '520 / 529 / 1865 (1049/1062/1084)'
  dim: 'shifted +10 arcsec controls at most 29 / 37 / 71'
- label: 'Novel DR4 primary matches after dedupe'
  value: '487 / 454 / 1620'
  dim: '1049 DR3 dedupe not checked (no on-disk list); Skydex applied to all fields'
- label: 'Roman Tier A recovery (1084, searchable)'
  value: '0 period/fixed-P; 1 screen pass rejected on vetting'
  dim: '449 searchable matched stars; shifted searchable 2 and 4, screen 0'
- label: 'Cuts frozen'
  value: '2026-12-13 05:23 UTC'
  dim: 'before matching; dated amendments for TAP geometry, flag-positive fetches, Tier-B systematic finding'
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
  - path: findings/code/{ID}/tables.txt
    label: 'Concatenated result tables: field counts, dedupe audit, Tier A/B/C results, pixel and vetting evidence'
  - path: findings/code/{ID}/run_all.sh
    label: 'Gated chain (1 worker, load<35): inventory, TAP queries, matching, dedupe, Tier A/B, adjudication, pixel/vet, entry'
  - path: findings/code/{ID}/00_inventory.py
    label: 'DR4 TAP_SCHEMA inventory and must-return controls (Sirius field, Algol field, M13 id/cone)'
  - path: findings/code/{ID}/01_gaia_query2.py
    label: 'DR4 cone-tile summary queries and flag-positive by-id table fetches (ESA TAP, generic client)'
  - path: findings/code/{ID}/02_match.py
    label: 'Proper-motion propagation to Roman epochs, 0.3 arcsec matching, shifted controls, characterisation'
  - path: findings/code/{ID}/03_dedupe.py
    label: 'DR3-era on-disk dedupe (id and position) and Skydex index check via match.py'
  - path: findings/code/{ID}/04_tierA_1084.py
    label: '1084 expanded deepvar-method light-curve tiers (screen, period, fixed-period with scrambles)'
  - path: findings/code/{ID}/05_tierB_visit.py
    label: 'Visit-coadd range test for all fields (later shown systematic-dominated; see pixel results)'
  - path: findings/code/{ID}/06_summary.py
    label: 'Summary tables and match/Tier-A figure from the final tables'
  - path: findings/code/{ID}/06b_adjudicate.py
    label: 'Novel-first adjudication per frozen claim-ready rules (point-like, saturation, shifted controls)'
  - path: findings/code/{ID}/07_pixel_tierB.py
    label: 'L2 pixel aperture verification of top Tier-B objects at catalogue-extreme visits'
  - path: findings/code/{ID}/08_vet_screenobj.py
    label: 'Per-filter and split-half replication vet of the sole Tier-A screen passer'
  - path: findings/code/{ID}/09_make_entry.py
    label: 'This entry generator'
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent) on the public products'
reported_to: not yet
observed_by:
  telescope: Nancy Grace Roman Space Telescope
  program: '1049, 1062, 1084 (public commissioning release); Gaia DR4 (ESA)'
---

## What was searched

Gaia DR4 (ESA TAP, queried 2026-12-13; generic client, sequential, read-only). The TAP_SCHEMA inventory lists 120 gaiadr4 tables including 19 vari tables. Must-return controls passed before any matching: a Sirius-field 0.1-degree cone in gaia_source, a 2-arcsec round-trip on a returned source, an Algol-field vari_summary cone (18 rows; Algol itself, G about 2.2, is absent from the DR4 vari tables as a bright saturated star — recorded, not treated as a path failure), the DR3 M13 eclipsing canary source_id 1328057733933165056 in DR4 vari_summary (its DR4 eclipsing flag is false: a genuine DR3-to-DR4 class change), and an M13 eclipsing cone (3 rows).

Searched tables (every one returned rows or a genuine zero; no table failed): gaia_source (join partner, epoch 2017.5) and vari_summary as the denominator, vari_classifier_result for DR4 class, and period tables vari_rrlyrae, vari_cepheid, vari_eclipsing_binary, vari_long_period_variable, vari_short_timescale and vari_rotation_modulation, plus presence fetches for vari_flaring_star, vari_yso, vari_agn and vari_pms_oscillator. Presence was fetched by source_id for vari_summary flag-positive rows only, after verifying on 1049 that the summary in_vari_* flag counts exactly equal fully-queried table totals. Not searched (stated): vari_microlensing, vari_planetary_transit, vari_compact_companion and vari_rad_vel_statistics (non-stellar-variability/NSS scope), and the feature tables vari_classifier_feature, vari_gvd_classifier_feature and vari_unsupervised beyond their summary flags.

Footprint query boxes were supersets of the Roman masters (1049: RA 149.0-151.5, Dec 1.2-3.2; 1062: RA 57.5-60.5, Dec -50.5 to -48.0; 1084: RA 259.5-267.5, Dec 71.5-74.5). vari_summary rows in box: 3322, 3649 and 7526. Matching propagated Gaia positions from 2017.5 to each field median Roman epoch (2026.863, 2026.761, 2026.849) and matched nearest neighbours within 0.3 arcsec (radius from the gaiavars DR3 astrometry audit: median propagated separation 0.0044 arcsec). Primary matches: 520, 529 and 1865 (median separations 0.0072, 0.0068 and 0.0080 arcsec), against +10-arcsec shifted controls of at most 29, 37 and 71 and 60-arcsec controls of at most 20, 18 and 66. Secondary no-proper-motion catalogue-position matches add 38, 16 and 96 rows and are counted separately throughout.

## Novelty dedupe

A primary match is prior-known if it exactly matches an on-disk DR3-era list (PFAC: the gaiavars DR3 vari_summary cone, 209 ids; 1062: the 40-id gaia_variables list), matches such a list within 1 arcsec after propagation, or hits the Skydex index within 5 arcsec (index of 2026-12-12). Prior-known among primary matches: 33 in 1049 (Skydex only — no DR3 vari list for COSMOS exists on disk, so that dedupe is not checked there), 75 in 1062 (39 list ids and 36 Skydex hits), and 245 in 1084 (108 DR3 ids, 123 DR3 positions within 1 arcsec, 132 Skydex hits). Novel-DR4 primary matches remaining: 487, 454 and 1620. Of these, DR4 period-known rows number only 23, 15 and 74 (mostly short-timescale and rotation periods); most novel rows have no DR4 class (363, 340 and 1194 with no classifier best class) — the DR4 vari_summary denominator is dominated by classifier-feature detections rather than classified periodic variables. VSX and SIMBAD were not queried (nothing is submitted anywhere by this search); known-variable flagging rests on the on-disk lists and Skydex above.

## Roman verification (the result)

1084 Tier A (per-exposure light curves recomputed with the deepvar method for all master-matched DR4 rows, jitter and ensemble offsets applied): 449 of 1961 matched rows are searchable at deepvar coverage cuts. Screen passes: 1 real (a novel row), 0 in either shifted control (searchable 2 and 4). Period tier: 0. Fixed-period tier at the DR4 period (amplitude at least 0.10, at least 5 sigma, 200-scramble fraction below 0.01): 0. The single screen passer (Gaia DR4 1652292477325187584, Roman master rid 448273, no DR4 period or class) fails vetting decisively: per-filter phases at its best period span 0.16 to 0.81 cycles, the signal is carried by repeated F158/F184 dips to -78 percent on two dates against a neighbour 0.83 arcsec away (ext_f158 = 0.72, not point-like), and clipping the extreme points leaves a fixed-period amplitude of 0.001. It is rejected as a blend/outlier artefact and is not claimed.

Visit-coadd Tier B was applied to all fields as frozen, and passes many rows (stars passing in at least one filter: 21, 293 and 588 real against 0, 11 and 18 shifted). Two independent checks show these passes are tile systematics, not source fluxes: per-exposure catalogue scatter (magstd_f158) for the top Tier-B objects is only 0.006-0.045 mag while their visit-coadd ranges reach 90-320 percent; and L2 pixel aperture fluxes at the catalogue-extreme visits give ratios 0.975 and 0.998 where the catalogues claim 5.36 and 3.06. Tier-B-only objects are therefore not promoted to candidates. Catalogue-extreme pixel sampling for a third (1049 AGN-classified) object was incomplete (one usable exposure; the minimum-visit members sampled did not land on the source), recorded as such; its magstd is likewise inconsistent with the catalogue range. Tier C (per-exposure magstd at least 0.10 mag with at least 20 F158 detections) selects zero novel objects in 1049 and 1062; the largest raw magstd values belong to bright saturated stars (F158 about 13-15), excluded by the frozen saturation guard.

No novel DR4 variable survives Roman confirmation in any field. No candidate is claimed, so no single-date latent-image claim arises; the pixel checks above span multiple visits, detectors and dates, and no predecessor-exposure (persistence) test was needed for a claim. The latent test is recorded as not applicable to any claimed source because nothing is claimed.

## Limits and not-checked items

Roman confirmation sensitivity is field-dependent: 1084 Tier A is searchable for 449 of 1961 matched rows (periods 0.15-30 d; deepvar injections recover sine amplitudes at least 0.20 essentially completely in its sample, eclipses poorly), so long-period and short-duty-cycle DR4 variables are largely untested there. For 1049/1062 there is no per-exposure light-curve product on disk at the required depth, and the visit-coadd test proved systematic-dominated at the 15-percent range level. Unmatched DR4 rows (2754, 3090 and 5487 in the three boxes) are mostly outside the Roman master footprints or below its limits and were not decomposed further. Not checked: VSX, SIMBAD and any external variable catalogue (by design); DR3-era dedupe for 1049 (no on-disk list); the three feature tables beyond summary flags; NSS/exoplanet DR4 tables. Pixel verification was run only on the top Tier-B subset and the Tier-A vetting above; a full pixel pass over every Tier-B passer was not attempted because the sampled pixel tests already falsify the tier at its extremes.
"""
open(os.path.join(S,ID+".md"),"w").write(entry)
for f in ["00_inventory.py","01_gaia_query2.py","02_match.py","03_dedupe.py","04_tierA_1084.py","05_tierB_visit.py","06_summary.py","06b_adjudicate.py","07_pixel_tierB.py","08_vet_screenobj.py","09_make_entry.py","run_all.sh"]:
    src=os.path.join(ROOT,"code/muse_gaia4var",f)
    if os.path.exists(src): shutil.copy(src,os.path.join(S,"code",f))
print("ENTRY BUILT",S)
print("short_description chars:",len('DR4 vari matches 520/529/1865 vs shifted <=71; no novel DR4 variable survives Roman verification'))
