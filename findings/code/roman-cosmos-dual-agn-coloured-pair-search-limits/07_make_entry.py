import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json, shutil
from PIL import Image
# Provenance: adapted from code/muse_dualagn/07_make_entry.py (read-only reuse); limits outcome (no candidates pass §5-6).
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagncosm/results"; FIG=f"{BASE}/work/muse_dualagncosm/figs"
ID="roman-cosmos-dual-agn-coloured-pair-search-limits"
S=f"{BASE}/skydex/muse_dualagncosm/{ID}"; os.makedirs(S,exist_ok=True)
c=pd.read_csv(f"{OUT}/controls_summary.csv",dtype={"prog":str}).iloc[0]
D=pd.read_csv(f"{OUT}/system_dispositions.csv",dtype={"prog":str})
summ=json.load(open(f"{OUT}/pairs_summary.json")); AB=summ["real"]["AB"]; CC=summ["real"]["C"]
pos=pd.read_csv(f"{OUT}/positive_control_pairs.csv",dtype={"prog":str}).iloc[0]
pl=pd.read_csv(f"{OUT}/planted_test.csv"); plg=pl.groupby("sep").recovered.agg(["sum","count"])
cand=D[D.system_disposition.str.startswith("uncatalogued")].copy()
print("candidates",len(cand),flush=True)
for sid in ["DC0001","DC0004","DC0005","DC0022"]:
    src=f"{BASE}/work/muse_dualagncosm/cutouts/{sid}.png"
    if os.path.exists(src):
        Image.open(src).convert("RGB").save(f"{S}/{sid}.webp",quality=82); print(sid,os.path.getsize(f"{S}/{sid}.webp"),flush=True)
for f in ["controls.webp","skymaps.webp","montage40.webp"]:
    shutil.copy(f"{FIG}/{f}",f"{S}/{f}")
short="1049 COSMOS both-members AGN-coloured pairs 1-10 arcsec: no excess over controls; 22 pixel-pass pairs all catalogued"
assert len(short)<=120, len(short)
claim=(f"Search for pairs in program 1049 (COSMOS) in which BOTH members are point/compact (ext_f158<0.50, ndet_f158>=2, S/N>=8 in F158 and >=3 in F062) and independently pass the single available qsolocus colour box F062-F158 in [-0.40,+1.05] (aper02 EE-corrected magnitudes; tiers A/B m158 19-25), at 1.0-10.0 arcsec, deduped <0.5 arcsec (6797 raw / 4449 deduped members from the 589,695-row redcompact parent; counts reproduce the qsolocus 1049 funnel exactly). "
 f"Real pairs: {int(c.real)} vs label-permutation controls (C1a, clean positions, N fixed) {c.C1a_mean:.0f}+/-{c.C1a_sd:.0f}, uniform-in-footprint (C1b) {c.C1b_mean:.0f}+/-{c.C1b_sd:.0f}, 300-arcsec displaced {c.C2_mean:.0f}, colour-scramble {c.C3_mean:.0f}+/-{c.C3_sd:.0f} (degenerate with C1a for a single colour) and shifted-box (+0.7 mag) {int(c.C4_shift_p07_pairs)} pairs: the real count is BELOW the primary label-permutation control, so there is no population excess of dual-coloured pairs, as expected for a contamination-dominated single colour (qsolocus singles: real 3119/3678 vs shifted +0.7 5273/6810 in tiers A/B). "
 f"Pixel verification (L3, frozen brightest-first cap 40 systems of 293, both members m158>=20) finds two distinct point sources (PASS-TWO-POINT) in 22 of 40, 5 FAIL-BLEND/SINGLE, 1 FAIL-ARTEFACT and 12 AMBIGUOUS (10 cross-cell, 2 with a third bright neighbour). All 44 members of the 22 PASS systems are already catalogued objects (SIMBAD within 2 arcsec for 42/44, NED for 44/44: mostly COSMOS2015 galaxies, one SIMBAD AGN, one stellar entry; 2 systems are qsopair-parent-associated), so NO new pair candidate is claimed. No dual AGN is claimed for any system: one colour cannot establish AGN membership, and no redshift or spectroscopy is used.")
def q(s): return "'" + str(s).replace("'","''") + "'"
images=[]
for f,label in [("controls.webp","Real 1-10 arcsec pair counts (log) against label-permutation, uniform, displaced, colour-scrambled (degenerate with C1a for one colour) and shifted-box controls in 1049"),
                ("skymaps.webp","Box members (tiers A/B) in 1049 with pixel-sample systems circled"),
                ("montage40.webp","All 40 pixel-checked systems (F158 left, F062 right for member a): 22 PASS-TWO-POINT, 5 FAIL-BLEND/SINGLE, 1 FAIL-ARTEFACT, 12 AMBIGUOUS")]:
    images.append(f"  - src: findings/assets/{ID}/{f}\n    label: {q(label)}")
for sid in ["DC0001","DC0004","DC0005","DC0022"]:
    r=D[D.system_id==sid]
    if len(r):
        r=r.iloc[0]; images.append(f"  - src: findings/assets/{ID}/{sid}.webp\n    label: {q(f'{sid} pixel cutout, theta={r.theta:.2f} arcsec, disposition: {r.system_disposition}')}")
pass_rows=[]
for _,r in D[D.pixel_verdict=="PASS-TWO-POINT"].iterrows():
    notes=(str(r.member_notes_a)+" | "+str(r.member_notes_b))[:220]
    pass_rows.append(f"| {r.system_id} | {r.theta:.2f} | {r.ra_a:.6f} | {r.dec_a:+.6f} | {r.m158_a:.2f} | {r.ra_b:.6f} | {r.dec_b:+.6f} | {r.m158_b:.2f} | {r.system_disposition} | {notes} |")
pass_table="\n".join(pass_rows)
entry=f"""---
id: {ID}
name: 'Roman COSMOS (1049): dual AGN-coloured point-source pair search and its limits'
short_description: {q(short)}
claim: {q(claim)}
claim_type: null-result
status: candidate
kind: dual-agn-pair-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
{chr(10).join(images)}
  crosshair: false
  fov_arcsec: 6.0
  survey: auto
  blink_surveys: []
  scale_label: 'cutouts in attached candidate panels'
  figure: findings/assets/{ID}/controls.webp
  figure_caption: 'Real pairs 1-10 arcsec (both members in the frozen single-colour box, tiers A/B, deduped) against five controls in 1049 (log scale)'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
summary_rows:
- label: Searched (parent, tiers A/B)
  value: '6797 raw / 4449 deduped single-colour box members (parent 589,695 rows)'
  dim: 'redcompact sample_1049 read-only; clean+box counts reproduce qsolocus 1049 funnel exactly (3/3 mag tiers, incl. shifted-box counts)'
- label: Real pairs 1-10 arcsec vs C1a label-permutation
  value: '355 vs 609+/-23 (C1b uniform 357+/-19; shifted box 1123)'
  dim: 'real is below the primary control: no population excess'
- label: Pixel verification (frozen cap 40)
  value: '22 PASS-TWO-POINT, 5 FAIL-BLEND/SINGLE, 1 FAIL-ARTEFACT, 12 AMBIGUOUS'
  dim: 'both members m158>=20, brightest mean first, of 293 systems; remainder catalogue-only'
- label: Dispositions of PASS systems
  value: '0 uncatalogued candidates; 2 known-AGN/QSO-associated, 20 catalogued galaxy/star-associated'
  dim: 'all 44 PASS members catalogued (SIMBAD <2 arcsec 42/44; NED 44/44); latent NOT_APPLICABLE multi-date for all 80 pixel members'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1049; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP), NED (TAP), qsopair Milliquas/DESI/Gaia-QSO parent lists.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1049 (COSMOS)
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: 'See attached code bundle and run_all.sh; they rebuild every table from the cached redcompact sample_1049 parent (read-only) and range-read L3 coadds for pixel checks (not retained).'
  data_inputs: 'Public Roman bucket L3/L4 products via cached sample_1049; SIMBAD Harvard TAP, NED TAP (read-only, canary-confirmed 2026-12-13); qsopair parents.csv and known-dual lists (read-only).'
---

## What was searched

Pairs at 1.0-10.0 arcsec in program 1049 (COSMOS, full footprint: parent RA 149.63-150.86, Dec +1.66 to +2.89, 396 cells) in which BOTH members are point/compact and independently pass the frozen qsolocus 1049S single-colour box. This is the COSMOS remainder of the 1062/1084 dual-coloured-pair search (PR1027 family), which excluded 1049 because it has only F062 and F158: the F106/F184 legs of the three-colour boxes cannot be mirrored and were not invented. Clean cuts are the qsolocus 1049 definition (aper02 EE-corrected magnitudes, S/N>=8 in F158, >=3 in F062, ext_f158<0.50, ndet_f158>=2); tiers A/B (m158 19-25) are candidate-eligible, tier C (432 raw members, 10 pairs) is counts-only. Members within 0.5 arcsec are collapsed before counting (6797 raw to 4449 deduped; the parent contains overlapping-cell duplicate detections, 1555 deduped of 3119 raw in tier A). Rules were frozen in a dated file before any 1049 pair counting in this search.

Boundaries, checked before freezing (Skydex index commit 732db32d via match.py --program 1049, plus on-disk searches): distinct from the 1062/1084 dualagn search (1049 explicitly excluded there); from qsolocus (SINGLE isolated sources — its 1049S box is reused here, its isolation cuts are not, and its singles result was contamination-dominated); from the close-quasar-pair search (known quasar parent plus companion, companion AGN evidence not required — here neither member needs a known parent and both must pass the box); from the sub-arcsecond dual-nucleus entry (known multi-wavelength AGN parents, 0.72-1.08 arcsec nuclei inside resolved hosts — here catalogue point sources at 1-10 arcsec selected by Roman colour alone; its two named 1049 systems are flagged in dedupe below, with zero matches); from muse_galaxypairs (extended photo-z galaxy pairs, 1084 only) and wave-2 muse_mergers morphology (1049 targets flagged below, zero overlaps); and from muse_tdenuc (single-date nuclear brightenings of extended galaxies). A wave-10 sibling named muse_pfacagnvar had no folders on disk when checked 2026-12-13 (recorded as not found).

## Real against controls

Attached controls figure and tables give every count. Real deduped pairs (355) lie BELOW label-permutation (609+/-23, 200 realisations at fixed N over clean positions — the primary chance estimate, which preserves the clean-sample clustering), at the uniform-in-footprint level (357+/-19), above the 300-arcsec-displaced control (288+/-{c.C2_sd:.0f}, which destroys ordinary clustering), equal to colour-scramble (609+/-15; for a single colour this control is mathematically the same random-subset construction as C1a and is reported only as a seed-consistency check), and far below the shifted-box control (1123 pairs for a +0.7 mag shifted box with 8105 deduped members). By the frozen excess criterion (real > C1a mean + 3 sd AND real > max(C2, C3, C4)) there is no population excess; the scoped conclusion is that both-member single-colour pairs occur at or below the chance rate implied by the clean population. Separation bins (deduped): 0.5-1 arcsec 5, 1-3: 28, 3-5: 54, 5-10: 273, 10-20: 989. No dense-cell concentration drives the count (largest cell contributes 45 of 6797 raw members).

Positive controls: qsopair parents with z=1-2.5 in the 1049 field F19 number {int(pos.known_z1_2p5_parents_F19)}; {int(pos.matched_box_lt2as)} match a tier A/B box member within 2 arcsec (97 distinct positions) and {int(pos.pairs_among_hit_1_10)} pair among themselves at 1-10 arcsec — singles are recovered into the box, but no known-QSO pair exists to recover. A planted catalogue test (synthetic members at 1,2,5,9 arcsec from isolated real members through the same finder) recovers {int(plg.loc[1.0,'sum'])}/20 at 1.0 arcsec (tangent-plane boundary effect, as in PR1027) and 20/20 at 2, 5 and 9 arcsec; this is a pipeline unit test, not a pixel completeness measurement, and no completeness claim is made.

## Pixel verification and dispositions

The frozen sample is the brightest-first 40 systems with both members m158>=20.0 (cap 40 of 293 systems; remainder catalogue-only). Each member was checked in L3 coadds (F158 + F062) for compactness/centring (centroid offset <=0.15 arcsec, PSF-like growth against a same-coadd star), presence in both filters, no third bright neighbour within 1.2 arcsec (partner excluded), no spike wedge toward a >50x neighbour, and not on an edge; same-cell systems additionally had to show two peaks within 3 px of the catalogue positions with a saddle below 0.5x the fainter peak in F158. Orientation was verified on the brightest source per filter (peak offsets 1.4 px in F158, 1.0 px in F062). Result: 22 PASS-TWO-POINT, 5 FAIL-BLEND/SINGLE (centroid/growth failures in F158), 1 FAIL-ARTEFACT (spike wedge), 12 AMBIGUOUS (10 cross-cell, for whom the saddle test cannot be applied by construction, and 2 with a third bright neighbour). Latent-image test: all 80 pixel-sample members are detected in F158 on >=2 distinct dates (ndates>=2 in the parent sample), so the predecessor-exposure latent test is NOT_APPLICABLE for every pixel-checked member.

COSMOS is a heavily catalogued field and this decides every PASS system: all 44 PASS members have a NED counterpart within 2 arcsec and 42/44 have a SIMBAD match within 2 arcsec, mostly COSMOS2015 galaxies (one SIMBAD AGN in DC0005a, independently a qsopair parent at z=2.74; DC0004's members both lie within 2 arcsec of the single qsopair parent F19_00049, i.e. a known object plus a close companion detection, not two new objects; one member, DC0022a, is a SIMBAD stellar entry). Under the frozen rules a candidate requires BOTH members uncatalogued, so the candidate count is ZERO. The 22 PASS systems are nevertheless two distinct point sources in Roman pixels; their SIMBAD redshifts (mostly photometric, differing between members in most systems) indicate projected pairs of catalogued galaxies/objects rather than a physical dual system, and no physical-pair or dual-AGN claim is made for any of them.

| system | theta (arcsec) | RA a | Dec a | m158 a | RA b | Dec b | m158 b | disposition | catalogue notes |
|---|---|---|---|---|---|---|---|---|---|
{pass_table}

Dedupe, all checked at <2 arcsec on pixel-sample members: muse_dualagn 1062/1084 systems — zero overlaps (nearest 295,992 arcsec; different field, as expected); muse_galaxypairs systems — zero (nearest 300,087 arcsec); wave-2 muse_mergers 1049 targets (30 rows) — zero within 10 arcsec; sub-arcsecond dual-nucleus named 1049 cores (J100047.67+020406.7 pair and CID-42) — zero within 2 arcsec (nearest 114 arcsec); qsopair known_in_footprint F19 list (257 rows) — zero hits against all 355 primary pairs. Skydex match.py (no rebuild) on pixel members returned only incidental table rows (close-quasar-pair control samples, a JWST transient control row, faint-proper-motion catalogue rows), none of which is a dual-AGN claim on these systems.

## Known-object checks

SIMBAD Harvard TAP and NED TAP 10-arcsec cones for the 44 PASS members, each canary-confirmed first with a must-return high-redshift cone (ULAS J1120+0641 region; SIMBAD 4 rows, NED 40 rows, 2026-12-13T16:10Z); all 88 cones answered. Local qsopair parents (Milliquas/DESI/DR16Q/Gaia-QSO/WISE-class lists) matched within 2 and 10 arcsec (4 pixel members within 2 arcsec of a parent, 11 within 10 arcsec). Unmatched in those services within the stated radii is the candidate criterion used here; every PASS member is matched, hence zero candidates.

## What was not checked / limits

- No spectroscopy, redshift measurement, variability, X-ray or radio evidence is used; AGN membership would rest only on one colour (F062-F158), which qsolocus showed is contamination-dominated for singles in 1049 (real singles below shifted-box counts in both tiers). Any future candidate from this parent needs additional bands before AGN language beyond "colour-consistent" is warranted.
- Pixel checks cover only the frozen brightest-first 40 of 293 systems (both members m158>=20); the remaining 253 systems are catalogue-only and no individual claim is made for them. Cross-cell systems (10 of the pixel sample) cannot pass the two-peak saddle test and are AMBIGUOUS by construction.
- No pixel-level injection efficiency is measured; the planted test is catalogue-level only. No forced photometry: sources below the S/N cuts cannot enter.
- A lensed-quasar interpretation is not tested for any system (no lens search was done), and neither is a common-redshift physical-pair interpretation, which would need redshifts (catalogued photometric redshifts differ between the members of most PASS systems).
- SIMBAD/NED cones were run only for PASS-TWO-POINT members (frozen scope); non-PASS pixel members and the 253 catalogue-only systems were not cone-checked individually beyond the local-list matches above. The Skydex index was not rebuilt (match.py on the 2026-12-13 index only).
- muse_pfacagnvar (named wave-10 sibling) had no folders on disk at check time; if it appears, its listed objects should be cross-flagged per object. Tier C and m158<19 sources are outside candidate scope by the frozen rules.

## Reproduce

The attached bundle contains the build (funnel-reproduction asserting qsolocus 1049 counts), pair finder with all controls and the planted test, the two-point-source pixel verifier, catalogue-check/dedupe and disposition scripts, figure maker and this generator, plus the dated rules file and all output tables bundled into one text file. run_all.sh lists the commands in order. L3 coadds are range-read and not retained.
"""
open(f"{S}/{ID}.md","w").write(entry)
parts=[]
def add(name,path,cols=None):
    if os.path.exists(path):
        t=pd.read_csv(path,dtype=str)
        if cols: t=t[[c for c in cols if c in t.columns]]
        parts.append(f"### {name}\n"+t.to_csv(index=False))
add("funnel_check.csv (qsolocus 1049 reproduction)",f"{OUT}/funnel_check.csv")
add("controls_summary.csv",f"{OUT}/controls_summary.csv")
parts.append("### pairs_summary.json (counts excerpt)\n"+json.dumps(dict(real=summ["real"],control=summ["control"]),indent=1,default=str)[:8000])
add("system_dispositions.csv",f"{OUT}/system_dispositions.csv",cols=["system_id","theta","pixel_verdict","same_cell","ra_a","dec_a","m158_a","ra_b","dec_b","m158_b","system_disposition","member_disp_a","member_disp_b","member_notes_a","member_notes_b","ndates_a","ndates_b"])
add("pixel_verdicts.csv (key columns)",f"{OUT}/pixel_verdicts.csv",cols=["system_id","theta_pair","same_cell","saddle_ratio","saddle_pass","pixel_verdict","a_off_f158","b_off_f158","a_growth_f158","b_growth_f158"])
pl2=pl.groupby("sep").recovered.agg(["sum","count"]); parts.append("### planted_test.csv (grouped)\n"+pl2.to_csv())
add("positive_control_pairs.csv",f"{OUT}/positive_control_pairs.csv")
add("latent_scope.csv (summary counts)",f"{OUT}/latent_scope.csv")
parts.append("### known_log.txt\n"+open(f"{OUT}/known_log.txt").read())
add("known_pass_members.csv",f"{OUT}/known_pass_members.csv")
add("pixel_members_known_local.csv (key columns)",f"{OUT}/pixel_members_known_local.csv",cols=["system_id","role","ra","dec","parent_sep","parent_pid","parent_z","known_dual_sep","dedupe_dualagn_sep","dedupe_galaxypairs_sep","dedupe_mergers_sep","dedupe_mergers_code","dedupe_subarcsec_sep","dedupe_subarcsec_name"])
open(f"{S}/tables.txt","w").write("\n".join(parts))
print("entry written",len(entry),"chars; candidates",len(cand),flush=True)
print("DONE07")
