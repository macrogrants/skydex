import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json, glob, shutil
from PIL import Image
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagn/results"; FIG=f"{BASE}/work/muse_dualagn/figs"
ID="roman-dual-agn-coloured-pair-search-limits"
S=f"{BASE}/skydex/muse_dualagn/{ID}"; os.makedirs(S,exist_ok=True)
summ=json.load(open(f"{OUT}/pairs_summary.json")); c2b=pd.read_csv(f"{OUT}/controls02b_summary.csv",dtype={"prog":str})
D=pd.read_csv(f"{OUT}/system_dispositions.csv",dtype={"prog":str})
cand=D[D.system_disposition.str.startswith("uncatalogued")].copy()
def crow(prog):
    r=c2b[c2b.prog==prog].iloc[0]; o=summ["controls"][f"{prog}_{'1062P' if prog=='1062' else '1084A'}"]
    return r,o
r62,o62=crow("1062"); r84,o84=crow("1084")
# individual cutouts webp for 6 candidates
for sid in ["DA0001","DA0003","DA0006","DA0018","DA0021","DA0032"]:
    src=f"{BASE}/work/muse_dualagn/cutouts/{sid}.png"
    if os.path.exists(src):
        Image.open(src).convert("RGB").save(f"{S}/{sid}.webp",quality=82)
        print(sid,os.path.getsize(f"{S}/{sid}.webp"),flush=True)
for f in ["controls.webp","skymaps.webp","montage40.webp"]:
    shutil.copy(f"{FIG}/{f}",f"{S}/{f}")
short="Both-members AGN-coloured pairs at 1-10 arcsec in 1062/1084: no population excess; 31 tentative pixel-pass pairs"
assert len(short)<=120, len(short)
claim=(f"Search for pairs in which BOTH members are point-like and pass the frozen qsolocus PR931 z~1-2.5 quasar colour box "
 f"(1062P: F062-F158 [-0.40,+1.05], F106-F158 [-0.35,+0.50], F158-F184 [-0.35,+0.45]; 1084A: F087-F158 [-0.50,+0.60] with the same F106/F184 cuts), "
 f"at 1.0-10.0 arcsec, in Roman programs 1062 and 1084 (tiers A/B, m158 19-25, deduped <0.5 arcsec: 2379 and 4111 members). "
 f"Real pairs: 1062 {int(r62.real_dedup_pairs)} vs label-permutation (C1a, clean positions, N fixed) {r62.C1a_mean:.0f}+/-{r62.C1a_sd:.0f}, uniform-in-footprint (C1b) {r62.C1b_mean:.0f}+/-{r62.C1b_sd:.0f}, "
 f"300-arcsec displaced {o62['C2_mean']:.0f}, colour-scrambled {r62.C3_mean:.0f}+/-{r62.C3_sd:.0f} and shifted-box {o62['C4_shiftbox_pairs']}; "
 f"1084 {int(r84.real_dedup_pairs)} vs C1a {r84.C1a_mean:.0f}+/-{r84.C1a_sd:.0f}, C1b {r84.C1b_mean:.0f}+/-{r84.C1b_sd:.0f}, displaced {o84['C2_mean']:.0f}, colour-scrambled {r84.C3_mean:.0f}+/-{r84.C3_sd:.0f} and shifted-box {o84['C4_shiftbox_pairs']}. "
 f"1084 shows no excess (real below C1a/C1b/C3). The 1062 excess is traced to two adjacent faint cells (057m50x37y49/50: 437 of 2454 raw members, 78-86% in-box, median m158 24.2-24.4; excluding them the raw pair count falls 2072 to 106) and no pixel-sample system lies in them, so it is clustering of the box-selected population, not a dual-AGN population. "
 f"Pixel verification (L3, frozen brightest-first cap 40 systems, both members m158>=20) finds two distinct point sources (PASS-TWO-POINT: both peaks within 3 px, saddle <0.5x min peak, both compact/centred/present in F158+primary) in 35 of 40; dispositions: 31 uncatalogued AGN-coloured pair candidates (no redshift claimed), 2 known-QSO-plus-companion systems, 2 NED-galaxy-associated systems, 3 FAIL-BLEND/SINGLE and 2 cross-cell AMBIGUOUS complete the 40. "
 f"Known z=1-2.5 QSO positive controls in-box (29 in 1062, 11 in 1084 matched <2 arcsec) form no 1-10 arcsec pair. No dual AGN is claimed for any system: colour-box membership alone is contamination-dominated for singles (qsolocus PR931), and the pixel test proves two point sources, not two AGN.")
def q(s):
    return "'" + str(s).replace("'","''") + "'"
cuts=[]
for sid,label in [("DA0001","1062/1084 pixel sample"),("DA0006",""),("DA0021",""),("DA0032","")]:
    pass
images=[]
for f,label in [("controls.webp","Real 1-10 arcsec pair counts (log) against label-permutation, uniform, displaced, colour-scrambled and shifted-box controls, per family"),
                ("skymaps.webp","Box members (tiers A/B) per field with pixel-sample systems circled; magenta cross in 1062 marks the centre of the two dense faint cells that drive the pair excess"),
                ("montage40.webp","All 40 pixel-checked systems (F158 left, primary filter right for member a): 35 PASS-TWO-POINT, 3 FAIL-BLEND/SINGLE, 2 cross-cell AMBIGUOUS")]:
    images.append(f"  - src: findings/assets/{ID}/{f}\n    label: {q(label)}")
for sid in ["DA0001","DA0003","DA0006","DA0018","DA0021","DA0032"]:
    r=D[D.system_id==sid]
    if len(r):
        r=r.iloc[0]; images.append(f"  - src: findings/assets/{ID}/{sid}.webp\n    label: {q(f'{sid} pixel-pass cutout, theta={r.theta:.2f} arcsec, disposition: {r.system_disposition}')}")
cand_rows=[]
for _,r in cand.iterrows():
    cand_rows.append(f"| {r.system_id} | {r.prog} | {r.theta:.2f} | {r.ra_a:.6f} | {r.dec_a:+.6f} | {r.m158_a:.2f} | {r.ra_b:.6f} | {r.dec_b:+.6f} | {r.m158_b:.2f} | {r.member_notes_a} {r.member_notes_b} |")
cand_table="\n".join(cand_rows)
known_rows=[]
for _,r in D[D.pixel_verdict=="PASS-TWO-POINT"].iterrows():
    if not str(r.system_disposition).startswith("uncatalogued"):
        known_rows.append(f"| {r.system_id} | {r.prog} | {r.theta:.2f} | {r.system_disposition} | a: {r.member_disp_a} / {r.member_notes_a} | b: {r.member_disp_b} / {r.member_notes_b} |")
entry=f"""---
id: {ID}
name: 'Roman fields: dual AGN-coloured point-source pair search and its limits (1062/1084)'
short_description: {q(short)}
claim: {q(claim)}
claim_type: null-result
status: candidate
kind: dual-agn-pair-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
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
  figure_caption: 'Real pairs 1-10 arcsec (both members in the frozen qsolocus box, tiers A/B, deduped) against five controls per family (log scale)'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Searched (masters, tiers A/B)
  value: '1062: 2454 raw / 2379 deduped box members; 1084A: 4534 / 4111'
  dim: 'highz masters read-only; clean+box counts reproduce qsolocus PR931 funnel exactly (9/9 cells)'
- label: Real pairs 1-10 arcsec vs C1a label-permutation
  value: '1062: 2056 vs 350+/-43; 1084A: 516 vs 654+/-24'
  dim: '1062 excess is two faint dense cells (see claim); 1084 no excess'
- label: Pixel verification (frozen cap 40)
  value: '35 PASS-TWO-POINT, 3 FAIL-BLEND/SINGLE, 2 cross-cell AMBIGUOUS'
  dim: 'both members m158>=20, brightest mean first; two-peak saddle test in F158'
- label: Dispositions of PASS systems
  value: '31 uncatalogued candidates, 2 known-QSO+companion, 2 NED-galaxy-associated'
  dim: 'SIMBAD/NED 10 arcsec cones (canary-confirmed 2026-12-12/13), qsopair parents <2 arcsec, Skydex match.py'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP), NED (TAP), qsopair Milliquas/DESI/Gaia-QSO parent lists.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table from the public bucket catalogues via the cached highz masters (read-only) and range-read L3 coadds for pixel checks (not retained).'
  data_inputs: 'Public Roman bucket L3/L4 products via cached masters; SIMBAD Harvard TAP, NED TAP (read-only, canary-confirmed); qsopair parents.csv and known-dual lists (read-only).'
---

## What was searched

Pairs at 1.0-10.0 arcsec in which BOTH members are point-like (ext_f158<0.20, ext_f106<0.50, ndet_f158>=2, S/N cuts as qsolocus PR931) and independently pass the frozen qsolocus AGN colour box (1062P and 1084A tiers; tiers A/B m158 19-25 only for candidates). Members within 0.5 arcsec are collapsed before counting (overlapping-cell duplicates). Rules were frozen in a dated file before any pair counting in this search; one dated amendment replaced a vacuous first control (position permutation among members, which leaves the position set unchanged) with label permutation at fixed N and a uniform-in-footprint control, after seeing only that the first control returned the real count exactly.

Boundaries, checked before freezing: distinct from galaxypairs PR819 (both members EXTENDED photo-z galaxies, 1084 only, no AGN colour), from qsolocus PR931 (SINGLE isolated point sources; its box is reused here, its isolation cuts are not), from xray PR761 (counterparts of archival X-ray sources by position; here Roman-only colours), from the close-quasar-pair search (known quasar parent plus companion, companion AGN evidence not required; here neither member needs a known parent and both must pass the box), and from lensedqso/lensedgal (multiples around a lens galaxy; no lens is required or claimed here, and a lens interpretation remains untested for every system below).

## Real against controls

Attached controls figure and tables give every count. In 1084A the real count (516) is BELOW label-permutation (654+/-24), uniform-in-footprint (553+/-29), colour-scramble (690+/-36) and shifted-box (1234) controls, and above only the 300-arcsec-displaced control (398), which destroys ordinary clustering: no excess. In 1062P the real count (2056) exceeds every control (label-permutation 350+/-43, uniform 113+/-10, displaced 207, colour-scramble 345+/-37, shifted-box 336), but a diagnostic run after the frozen counts shows the excess is entirely two adjacent cells, 057m50x37y49 (288 raw members) and x37y50 (149), where 78-86% of clean point sources pass the box (field average about 31%) at median m158 24.2-24.4: excluding those two cells the raw pair count falls from 2072 to 106, and none of the 40 pixel-sample systems lies in them. That is spatial clustering of the box-selected (mostly stellar) population in a faint dense concentration, not evidence for dual AGN at the bright magnitudes that can be followed up. The 1084B weaker tier and tier C (m158 25-26.5) are reported in the tables for completeness and are never candidate-eligible (qsolocus: 1084B contamination-dominated, tier C point-like flag not trusted).

Positive controls: known z=1-2.5 QSOs (qsopair parents) matched to deduped box members within 2 arcsec number 29 (1062) and 11 (1084A); none forms a 1-10 arcsec pair with another known QSO, so there is no known-dual recovery in these fields (the only in-footprint known-dual list entries for 1062 are the DES J0352-4928 lens-galaxy images, none within 2 arcsec of a pair member; 1084 has none). A planted catalogue test (synthetic members at 1,2,5,9 arcsec from isolated real members, run through the same finder) recovers 160/160 at 2-9 arcsec and 15/40 at exactly 1.0 arcsec (tangent-plane offsets whose spherical separation falls below the 1.0 arcsec cut); this is a pipeline unit test, not a pixel-level completeness measurement, and no completeness claim is made.

## Pixel verification and dispositions

The frozen sample is the brightest-first 40 systems with both members m158>=20.0 (cap 40 of 525 primary systems; remainder catalogue-only). Each member was checked in L3 coadds (F158 + F062/F087) for compactness/centring (centroid offset <=0.15 arcsec, PSF-like growth against a same-coadd star), presence in both filters, no third bright neighbour within 1.2 arcsec (partner excluded), no spike wedge toward a >50x neighbour, and not on an edge; same-cell systems additionally had to show two peaks within 3 px of the catalogue positions with a saddle below 0.5x the fainter peak in F158. Result: 35 PASS-TWO-POINT, 3 FAIL-BLEND/SINGLE, 2 AMBIGUOUS (cross-cell, saddle not checkable). Latent-image test: all PASS members except one are detected in F158 on 2-9 distinct dates (multi-visit masters), so the predecessor-exposure latent test is NOT_APPLICABLE for them; the single exception is a known Gaia-QSO member (DA0007b, one date, two visits), whose system is dispositioned known and not claimed.

Non-candidate PASS systems:

| system | field | theta (arcsec) | disposition | member a | member b |
|---|---|---|---|---|---|
{chr(10).join(known_rows)}

The remaining 31 PASS systems have no SIMBAD match within 10 arcsec for either member, no qsopair parent within 2 arcsec, and no NED galaxy within 2.5 arcsec (several members have unclassified WISEA NED counterparts, noted per member in the tables; SIMBAD returned no match within 10 arcsec for any of the 70 PASS members). They are listed below as tentative AGN-coloured pair candidates for spectroscopic follow-up ONLY. Given the population-level result (no excess in 1084; 1062 excess explained by a faint dense concentration outside this sample) and the qsolocus PR931 single-source null (the same box shows no excess over shifted/scrambled controls for singles, i.e. it captures the ordinary stellar locus), the expected interpretation of most or all of these is chance projections of field stars/galaxies, stellar pairs, or galaxy pairs - not dual AGN. No redshift is measured for any member, and no system is claimed as a dual AGN, a physical pair, or a lens.

| system | field | theta (arcsec) | RA a | Dec a | m158 a | RA b | Dec b | m158 b | catalogue notes |
|---|---|---|---|---|---|---|---|---|---|
{cand_table}

## Known-object checks

Skydex index via match.py (no rebuild) on pixel-sample members; local qsopair parents (Milliquas/DESI/DR16Q/Gaia-QSO/WISE-class lists in parents.csv) within 2 and 10 arcsec; SIMBAD Harvard TAP and NED TAP 10-arcsec cones for PASS members, each canary-confirmed first with a must-return high-redshift cone (ULAS J1120+0641 region; SIMBAD 4 rows, NED 40 rows, 2026-12-12/13); known-dual lists (qsopair known_in_footprint.csv: 352 rows, 6 in F09/1062 and none in F34/1084; close-quasar-pair positive_controls.csv likewise has no F09/F34 row) matched to all primary pairs. Query failures would be recorded as not checked; all 70 PASS-member cones answered. Unmatched here means unmatched in those services within the stated radii, not certified new.

## What was not checked / limits

- No spectroscopy, redshift, variability, X-ray or radio evidence is used for any candidate; AGN membership rests only on the qsolocus colour box, which is contamination-dominated for singles.
- Pixel checks cover only the frozen brightest-first 40 of 525 systems (both members m158>=20); the remaining 485 systems are catalogue-only and no individual claim is made for them. The 1062 dense-cell concentration (437 raw members in two cells) is characterised only by counts, magnitudes and one SIMBAD cone at its centre (2 rows: NAME E 1 and a Gaia DR3 source); its nature is not identified here.
- Cross-cell systems (2 of the pixel sample) cannot pass the two-peak saddle test and are AMBIGUOUS by construction.
- No pixel-level injection efficiency is measured; the planted test is catalogue-level only. No forced photometry: sources not catalogued at the S/N cuts cannot enter.
- A lensed-quasar interpretation (two images of one AGN) is not tested for any system (no lens search was done); neither is a physical-pair (common-redshift) interpretation, which would need redshifts.
- 1049 is out of scope (single colour, never pooled) and 1084B/tier C are counts-only secondaries.

## Reproduce

The attached bundle contains the build (funnel-reproduction asserting qsolocus counts), pair finder with all controls and the planted test, the two-point-source pixel verifier, catalogue-check and disposition scripts, figure maker and this generator, plus the dated rules file (with Amendment A1) and all output tables bundled into one text file. run_all.sh lists the commands in order. L3 coadds are range-read and not retained.
"""
open(f"{S}/{ID}.md","w").write(entry)
# tables bundle
parts=[]
def add(name,path,cols=None):
    if os.path.exists(path):
        t=pd.read_csv(path,dtype=str)
        if cols: t=t[[c for c in cols if c in t.columns]]
        parts.append(f"### {name}\n"+t.to_csv(index=False))
add("funnel_check.csv (qsolocus reproduction)",f"{OUT}/funnel_check.csv")
add("controls02b_summary.csv",f"{OUT}/controls02b_summary.csv")
add("controls_summary.csv (C2/C3/C4 from first run)",f"{OUT}/controls_summary.csv")
parts.append("### pairs_summary.json\n"+open(f"{OUT}/pairs_summary.json").read())
add("system_dispositions.csv",f"{OUT}/system_dispositions.csv")
add("pixel_verdicts.csv (key columns)",f"{OUT}/pixel_verdicts.csv",cols=["system_id","prog","tier","theta_pair","same_cell","saddle_ratio","saddle_pass","pixel_verdict","a_off_f158","b_off_f158","a_growth_f158","b_growth_f158"])
pl=pd.read_csv(f"{OUT}/planted_test.csv"); parts.append("### planted_test.csv (grouped)\n"+pl.groupby(["prog","sep"]).recovered.agg(["sum","count"]).to_csv())
add("positive_control_pairs.csv",f"{OUT}/positive_control_pairs.csv")
add("latent_scope.csv",f"{OUT}/latent_scope.csv")
parts.append("### known_log.txt\n"+open(f"{OUT}/known_log.txt").read())
add("known_pass_members.csv",f"{OUT}/known_pass_members.csv")
open(f"{S}/tables.txt","w").write("\n".join(parts))
print("entry written",len(entry),"chars; candidates",len(cand),flush=True)
print("DONE07")
