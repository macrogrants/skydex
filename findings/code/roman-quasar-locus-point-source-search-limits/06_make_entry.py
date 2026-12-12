import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, glob, shutil
from PIL import Image
BASE="the project root"; OUT=f"{BASE}/work/muse_qsolocus/results"
ID="roman-quasar-locus-point-source-search-limits"; SD=f"{BASE}/skydex/muse_qsolocus/{ID}"
os.makedirs(SD,exist_ok=True)
F=pd.read_csv(f"{OUT}/funnel.csv",dtype={"prog":str})
REC=pd.read_csv(f"{OUT}/positive_recovery.csv",dtype={"prog":str})
TH=pd.read_csv(f"{OUT}/theory_colours.csv")
Samp=pd.read_csv(f"{BASE}/work/muse_qsolocus/pixel_sample.csv",dtype={"prog":str})
Samp["orig_i"]=range(len(Samp))
V=pd.read_csv(f"{OUT}/pixel_verdicts.csv",dtype={"prog":str})
V["orig_i"]=V.cid.str.rsplit("_",n=1).str[-1].astype(int)
try: KN=pd.read_csv(f"{OUT}/known_pixel_passers.csv",dtype={"prog":str})
except Exception: KN=pd.DataFrame(columns=["cid","simbad","ned"])
try: LOC=pd.read_csv(f"{OUT}/pixel_sample_known_local.csv",dtype={"prog":str})
except Exception: LOC=Samp.copy()
M=Samp.merge(V,on=["orig_i","prog","cell","ra","dec"],how="left",suffixes=("","_v"))
M=M.merge(KN[["cid","simbad","ned","simbad_id","ned_id","simbad_sep","ned_sep"]] if "cid" in KN else KN,on="cid",how="left")
if "parent_sep" in LOC:
    M=M.merge(LOC[["orig_i","parent_sep","parent_pid","parent_cats","parent_z","parent_zsrc"]],on="orig_i",how="left")
def failreasons(r):
    rs=[]
    for c in V.columns:
        if c.startswith("P1_") and r.get(c)==False: rs.append("P1 profile/centroid "+c[3:])
        if c.startswith("P2_") and r.get(c)==False: rs.append("P2 absent "+c[3:])
        if c.startswith("P3_") and r.get(c)==False: rs.append("P3 spike "+c[3:])
        if c.startswith("P4_") and r.get(c)==False: rs.append("P4 neighbour "+c[3:])
        if c.startswith("P5_") and r.get(c)==False: rs.append("P5 edge "+c[3:])
    return "; ".join(rs)
def disposition(r):
    if not (r.get("pixel_pass")==True):
        return "artefact/blend/galaxy (pixel fail: "+failreasons(r)+")"
    cats=str(r.get("parent_cats","")) if pd.notna(r.get("parent_cats")) else ""
    sep=r.get("parent_sep",np.inf)
    sim=str(r.get("simbad","")); ned=str(r.get("ned",""))
    if "type=" in sim:
        ot=sim.split("type=")[-1].split(" ")[0]
        if ot.startswith("*") or ot.startswith("WD") or "star" in ot.lower(): return "star (SIMBAD "+ot+")"
        if ot in ("G","rG","EmG","Seyfert","Sy1","Sy2") or "galaxy" in sim.lower(): return "known galaxy/AGN (SIMBAD "+ot+")"
        if ot in ("QSO","AGN","BLL"): return "known QSO (SIMBAD)"
    if pd.notna(sep) and sep<2 and any(k in cats for k in ["milliquas","desi","dr16q","gaiaqso","quaia"]):
        return f"known QSO ({r.get('parent_pid')}, z={r.get('parent_z')} via {r.get('parent_zsrc')})"
    if pd.notna(sep) and sep<2 and any(k in cats for k in ["csc21","xmm","marchesi","vla"]):
        return f"known AGN (X-ray/radio parent {r.get('parent_pid')})"
    if pd.notna(sep) and sep<2:
        return f"known catalogue source ({r.get('parent_pid')}, cats={cats})"
    if isinstance(r.get("ned_id"),str) and r.get("ned_id"):
        return "uncatalogued candidate (pixel pass; NED counterpart "+str(r.get("ned_id"))+", no classification/redshift; no SIMBAD or qsopair-parent match <2 arcsec)"
    return "uncatalogued candidate (pixel pass, no known match <10 arcsec in checked catalogues)"
M["disposition"]=M.apply(disposition,axis=1)
M.to_csv(f"{OUT}/dispositioned_pixel_sample.csv",index=False)
npass=int((M.pixel_pass==True).sum()); nunc=int(M.disposition.str.startswith("uncatalogued").sum())
# tables bundle
tabs=[]
def add(name,df):
    tabs.append(f"### {name}\n"+df.to_csv(index=False))
add("funnel.csv (frozen counts, real vs shifted/scrambled/extended)",F)
add("positive_recovery.csv",REC)
add("theory_colours.csv",TH)
add("dispositioned_pixel_sample.csv (120 brightest m158>=20 tier A/B passers)",M[["prog","tier","magtier","ra","dec","m_f158","ndet_f158","pixel_pass","disposition","parent_sep","parent_pid","parent_cats","parent_z","simbad","ned","simbad_sep","ned_sep","ndet_f158"]].to_string(index=False) if False else M[["prog","tier","magtier","ra","dec","m_f158","ndet_f158","pixel_pass","disposition","parent_sep","parent_pid","parent_cats","parent_z","simbad" if "simbad" in M else "prog","ned" if "ned" in M else "prog"]])
# actually write dispositioned compactly
cols=[c for c in ["prog","tier","magtier","ra","dec","m_f158","c1","disposition","parent_sep","parent_pid","parent_cats","parent_z","simbad","ned","simbad_sep","ned_sep","ndet_f158"] if c in M.columns]
tabs.append("### dispositioned candidates (compact)\n"+M[cols].to_csv(index=False))
try:
    sk=pd.read_csv(f"{OUT}/skydex_pixel_sample.csv"); tabs.append("### skydex_pixel_sample.csv\n"+sk.to_csv(index=False))
except Exception: pass
try:
    ep=pd.read_csv(f"{OUT}/epochs_uncatalogued.csv"); tabs.append(chr(10).join(["### epochs_uncatalogued.csv", ep.to_csv(index=False)]))
    la=pd.read_csv(f"{OUT}/latent_single_date.csv"); tabs.append(chr(10).join(["### latent_single_date.csv", la.to_csv(index=False)]))
except Exception as e:
    tabs.append("epochs/latent missing: "+str(e))
open(f"{SD}/tables.txt","w").write("\n".join(tabs)+"\n")
# figures + candidate cutouts
for fn in ["colour_colour.webp","funnel_counts.webp"]:
    shutil.copy(f"{OUT}/{fn}",f"{SD}/{fn}")
imgs=[]
def imgrec(src,label): imgs.append(f"  - src: findings/assets/{ID}/{src}\n    label: '{label}'")
imgrec("colour_colour.webp","Frozen colour boxes (dashed) with passers and known z=1-2.5 QSO controls (red crosses): 1062 F062-F158 vs F106-F158 (left), 1084 Tier A F087-F158 vs F106-F158 (right)")
imgrec("funnel_counts.webp","Frozen-box counts per field/tier/magnitude tier (log scale): real (dark) against +0.7 mag shifted box and independently scrambled colours")
cand=M[M.pixel_pass==True].copy()
cutmap={}
for _,r in cand.iterrows():
    png=f"{BASE}/work/muse_qsolocus/cutouts/{r.cid}.png"
    if os.path.exists(png):
        im=Image.open(png).convert("RGB"); dst=f"{SD}/{r.cid}.webp"; im.save(dst,"WEBP",quality=82); cutmap[r.cid]=f"{r.cid}.webp"
for _,r in cand.iterrows():
    if r.cid in cutmap:
        lab=(r.cid+" pixel-pass cutout; disposition: "+str(r.disposition)[:110]).replace(chr(39),"")
        imgrec(cutmap[r.cid],lab)
# claim numbers
def frow(prog,tier,mt):
    s=F[(F.prog.astype(str)==str(prog))&(F.tier==tier)&(F.magtier==mt)]
    return s.iloc[0] if len(s) else None
parts=[]
for prog,tier in [("1062","1062P"),("1084","1084A"),("1084","1084B"),("1049","1049S")]:
    for mt in ["A","B"]:
        r=frow(prog,tier,mt)
        if r is not None: parts.append(f"{prog} {tier} tier {mt}: real {int(r.real)} vs +0.7-shifted {int(r['shift+0.7'])} vs scrambled {float(r.scramble_mean):.0f}")
claim=("A search for point sources in the z~1-2.5 quasar colour locus (detected in all "
 "required Roman filters; frozen boxes in the attached rules) in programs 1062 (EDFS), 1084 (PFAC) "
 "and, as a single-colour secondary tier, 1049 (COSMOS) finds no population in excess of shifted-box "
 "or scrambled-colour controls in the usable magnitude tiers. Frozen-box counts (clean point-like, "
 "ndet>=2): "+", ".join(parts)+" (tier C counts and extended-source gauges are in the attached tables; "
 "tier C shows excess over scramble but the extended gauge is many times larger, so the point-like flag "
 "is not trusted there). Positive controls (qsopair Milliquas/DESI/Gaia-QSO parents, z=1-2.5, matched "
 "under 2 arcsec): 1062, 34 of 44 in the clean sample and 31 of those 34 in the box; 1084 Tier A, 14 of 72 "
 "clean (F087 coverage) and 13 in box; 1049 recovery is catalogue-subset dependent (Gaia-QSO 32 of 33 clean "
 "in box, Milliquas 78 of 120). Pixel verification of the brightest 120 tier A/B passers with m158>=20 "
 f"passes {npass}; of those, {nunc} are uncatalogued in the checked catalogues and listed as tentative "
 "colour-consistent candidates only (no redshift claimed). The rest are known QSOs/stars/galaxies or "
 "pixel failures. Because the population shows no excess over controls, the uncatalogued subset is the "
 "clean tail of the ordinary stellar/galaxy locus, not a claimed new population. Distinct from highz "
 "dropouts (blue-absent, z>6), redcompact (F158-F184>=0.80) and xray counterparts (archival X-ray "
 "positions); boundaries are in the attached rules.")
unc=M[M.disposition.str.startswith("uncatalogued")]
rows=[]
for _,r in unc.iterrows():
    rows.append(f"| {r.ra:.6f} | {r.dec:+.6f} | {r.prog} {r.tier} {r.magtier} | {r.m_f158:.2f} | {r.get('simbad','')} | {r.get('ned','')} |")
candtab="\n".join(rows) if rows else "| none | | | | | |"
entry=f"""---
id: {ID}
name: 'Roman fields: quasar-locus point-source search and its limits (1062/1084/1049)'
short_description: 'QSO-locus point sources in Roman 1062/1084/1049: no excess over controls; limits stated'
claim: '{claim}'
claim_type: null-result
status: candidate
kind: quasar-locus-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
{chr(10).join(imgs)}
  crosshair: false
  fov_arcsec: 6.0
  survey: auto
  blink_surveys: []
  scale_label: 'cutouts in attached candidate panels'
  figure: findings/assets/{ID}/funnel_counts.webp
  figure_caption: 'Frozen-box counts per field/tier/magnitude tier: real against +0.7 mag shifted and scrambled controls'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1062
- Roman WFI program 1084
- Roman WFI program 1049
summary_rows:
- label: Searched (masters)
  value: '1062: 1,338,573 rows; 1084: 3,285,788; 1049 sample: 589,695'
  dim: 'highz masters (1062/1084) and redcompact stacked sample (1049), read-only; clean point-like subsets in attached funnel table'
- label: Frozen-box passers tier A/B (real / +0.7 shifted / scrambled)
  value: 'see claim and funnel figure'
  dim: 'point-like, ndet_f158>=2, SN cuts; boxes frozen in dated rules before counting'
- label: Positive-control recovery (z=1-2.5 known QSOs)
  value: '1062: 31/44 through clean+box; 1084A: 13/72 (14 clean); 1049 subset-dependent'
  dim: 'qsopair parents (Milliquas/DESI/DR16Q/Gaia-QSO), matched under 2 arcsec'
- label: Pixel verdicts (brightest 120, m158>=20, tier A/B)
  value: '{npass} pass of 120; {nunc} uncatalogued candidates'
  dim: 'L3 coadd cutouts, compact/centred/present-in-filters/no-neighbour/no-spike criteria in rules'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062, 1084 and 1049; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP), NED (TAP), qsopair Milliquas/DESI/Gaia-QSO parent lists.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062, 1084 and 1049
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the public bucket catalogues (read-only cached masters/sample from the highz and redcompact searches).'
  data_inputs: 'Public Roman bucket L3/L4 products via cached masters; SIMBAD Harvard TAP, NED TAP (read-only, canary-confirmed); qsopair parents.csv (read-only); L3 coadds range-read for pixel checks, not retained'
---

## What was searched

Programs 1062 (EDFS/HLTDS demo; F062 F087 F106 F129 F158 F184), 1084 (PFAC; F087 F106 F129 F158 F184, F087 coverage sparse) and 1049 (COSMOS; F062+F158 only, secondary single-colour tier never pooled). This is a point-source COLOUR-LOCUS search for objects colour-consistent with z~1-2.5 quasars: a power-law AGN continuum (f_nu ~ nu^-0.5) gives F062-F158=+0.51, F087-F158=+0.32, F106-F158=+0.22, F158-F184=+0.08, between the hot-star locus (all colours negative) and the bulk stellar locus (1062 bright-star F062-F158 median +1.76). No redshift is claimed from colours alone.

Boundaries, all checked before freezing rules: distinct from highz (z>=6.5 dropouts ABSENT in blue filters, F158-F184 capped at 0.45; here detection at S/N>=8 in every required filter is required), from redcompact (F158-F184>=0.80; here <=+0.45), from bluecompact (very blue and extended; here point-like), from xray PR761 (counterparts of archival X-ray sources by position; here Roman-only colour selection), and from lensed/close-pair quasar searches (multiples/companions; here single isolated point sources).

Frozen boxes (dated rules file attached, written before any passer count; calibration from theory, the wdseq stellar-locus quantiles, and in-field known-QSO controls only): 1062 F062-F158 in [-0.40,+1.05] and F106-F158 in [-0.35,+0.50] and F158-F184 in [-0.35,+0.45]; 1084 Tier A (F087 usable) F087-F158 in [-0.50,+0.60] with the same F106/F184 cuts; 1084 Tier B (no usable F087) narrower F106/F129/F184 box, labelled weaker; 1049 F062-F158 in [-0.40,+1.05] alone. Clean sample: S/N>=10 in F158, >=8 in primary filters, point-like (ext_f158<0.20, ext_f106<0.50), at least 2 F158 detections, magnitude tiers A 19-23, B 23-25, C 25-26.5.

## Real against controls

Attached funnel table gives every count. In tiers A and B the real counts do not exceed the +0.7 mag shifted-box counts nor the independently scrambled-colour counts (see claim line for the numbers): the box captures the ordinary stellar-locus/galaxy colour distribution, not a distinct quasar population. 1084 Tier B captures ~90% of its clean sample in tier A (its F106/F129 colours barely separate quasars from stars), so it is contamination-dominated by construction. Tier C (m158 25-26.5) does exceed scrambled counts in places, but the extended-source gauge in the same box is 6-12 times the point-like passer count there, so the point-like classification at those magnitudes is not trusted and no tier-C candidate is promoted. 1049 (single colour) is likewise contamination-dominated (real below shifted in tiers A/B).

Positive controls (known z=1-2.5 QSOs from the qsopair parent lists, matched under 2 arcsec, run through the identical clean cuts and box): 1062, 34/44 clean, 31/34 of those in box; 1084 Tier A, 14/72 clean (F087 coverage is the bottleneck), 13/14 in box; 1084 Tier B, 21/72 clean, 13 in box; 1049, subset-dependent (Gaia-QSO 33 clean/32 in box; DR16Q 22/19; DESI 103/81; Milliquas 120/78; the CSC/XMM-dominated remainder mostly fails the point-like cut). Recovery is therefore proven for blue, point-like, optically selected quasars and is NOT proven for red/obscured or host-dominated AGN, which dominate the COSMOS control colours.

## Pixel verification and the uncatalogued subset

The brightest 120 tier A/B passers with m158>=20.0 (rule: brightest-first, cap 120, remainder catalogue-only) were checked in L3 coadd cutouts in the colour filters against pre-stated criteria (compact and centred within 0.15 arcsec with a PSF-like growth ratio against a same-coadd star, present in every filter used, no spike alignment, no close bright neighbour, not on an edge). {npass} of 120 pass. Dispositions for all 120 (known QSO / star / galaxy / artefact with the failing criterion / uncatalogued candidate) are in the attached tables, with SIMBAD and NED cone checks for pixel passers (canary-confirmed queries; failures recorded as not checked in the log table) and local Milliquas/DESI/Gaia-QSO parent matches under 2 and 10 arcsec for all 120.

Uncatalogued pixel-passers (no SIMBAD match within 10 arcsec and no qsopair parent within 2 arcsec; the NED column shows any WISE/2MASS counterpart within 10 arcsec, none with a classification or redshift; colour-consistent with z~1-2.5 quasars only, no redshift measured):

| RA (deg) | Dec (deg) | field/tier | m158 | SIMBAD (10 arcsec) | NED (10 arcsec) |
|---|---|---|---|---|---|
{candtab}

Given the population-level null (no excess over shifted/scrambled controls in usable tiers), these are reported as tentative candidates for spectroscopic follow-up, explicitly NOT as a new population and NOT as confirmed quasars. Epochs: 9 of the 15 are detected in F158 on 3-9 distinct dates (2026-10-01 to 2026-12-01). The other 6 rest on a single date (2026-11-06, two F158 visit coadds at the edge of coverage) and were given the predecessor-exposure latent test (same detector pixel in the two preceding exposures, L4 bright-source flux scaled by 1.2e-4 with 0.19 second-exposure decay): all 6 PASS with estimated latent flux 0 (no catalogue source within 6 px at that pixel in either predecessor). Per-candidate dates and latent details are in the attached epoch/latent tables.

## Known-object checks

Skydex index via match.py (no rebuild) on the pixel sample; local qsopair parents (Milliquas, DESI, DR16Q, Gaia-QSO, Quaia, Chandra/VLA) matched under 2/10 arcsec; SIMBAD Harvard TAP and NED TAP 10-arcsec cones for pixel passers, each service canary-confirmed first with a must-return high-redshift cone (ULAS J1120+0641 region). Query failures are recorded as not checked with reasons in the attached tables. Unmatched here means unmatched in those services within the stated radii, not certified new.

## What was not checked / limits

- No F213 in these programs; the reddest lever is F184 (1062/1084) and none in 1049.
- 1084 Tier A covers only the F087-usable minority of the field; Tier B is included for completeness and is contamination-dominated.
- 1049 has a single colour and no master catalogue in the highz set; it uses the redcompact stacked sample and is reported separately, never pooled.
- Forced photometry was not done: sources never catalogued at S/N cuts in a required filter cannot enter.
- Completeness/injection recovery was not measured beyond the positive-control recovery above; no completeness claim is made. Sensitivity is bounded by the control counts.
- Pixel checks cover only the stated brightest-120 subset (m158>=20, tiers A/B); the remaining ~19,000 tier A/B passers are catalogue-only and are not claimed individually. The population argument (no excess over controls) is what limits the search, not the subset.
- No spectroscopic confirmation exists for any candidate; no redshift beyond colour-consistency is claimed.

## Reproduce

The attached bundle contains the theory table, positive-control matcher, frozen selection with shifted/scrambled/extended controls, pixel-sample builder, L3 pixel verifier, catalogue-check script, figure maker and this generator, plus the dated rules file (with two dated amendments: scramble correction and pixel-sample magnitude floor, both recorded with what had been seen) and all output tables bundled into one text file. run_all.sh lists the commands in order. L3 coadds are range-read and not retained.
"""
open(f"{SD}/{ID}.md","w").write(entry)
print("wrote entry",len(entry),"uncatalogued",nunc,"pixelpass",npass)
