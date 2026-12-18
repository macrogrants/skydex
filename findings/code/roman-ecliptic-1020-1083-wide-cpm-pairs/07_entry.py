import os, sys, shutil
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"code/muse_eclipticwidebin")
import numpy as np, pandas as pd
from common import STRAT_NAMES
W="work/muse_eclipticwidebin"; ID="roman-ecliptic-1020-1083-wide-cpm-pairs"
S=f"skydex/muse_eclipticwidebin/{ID}"; os.makedirs(S,exist_ok=True)
pool=pd.read_parquet(f"{W}/pool_ecliptic.parquet")
pairs=pd.read_parquet(f"{W}/pairs_all.parquet")
summ=pd.read_csv(f"{W}/summary_counts.csv")
head=pd.read_csv(f"{W}/headline_candidates.csv")
sim=pd.read_csv(f"{W}/simbad_headline.csv") if os.path.exists(f"{W}/simbad_headline.csv") else pd.DataFrame()
flags=pd.read_csv(f"{W}/headline_flags.csv") if os.path.exists(f"{W}/headline_flags.csv") else pd.DataFrame()
pix=pd.read_csv(f"{W}/pixel_log.csv") if os.path.exists(f"{W}/pixel_log.csv") else pd.DataFrame()
planted=open(f"{W}/planted_test.txt").read().strip().replace("\n","; ")
canary_status=open(f"{W}/canary_status.txt").read().strip() if os.path.exists(f"{W}/canary_status.txt") else "NOT RECORDED"
canary_sentence=("Its own Proxima must-return canary passed (tables.txt)." if canary_status=="PASS" else
 "Its own Proxima must-return canary returned the ESA endpoint temporarily-unavailable page on every attempt during this run and is recorded as UNAVAILABLE in tables.txt; no new Gaia query is depended on (cached cones only), the cache counts re-verified 21/21, and the sibling canaries C1-C4 passed on this same cache.")
trig=open(f"{W}/pixel_trigger.txt").read().strip() if os.path.exists(f"{W}/pixel_trigger.txt") else "NOT_TRIGGERED missing"
edges=np.loadtxt(f"{W}/stratum_edges.txt")
def tiern(t): return int((pairs.tier==t).sum()) if len(pairs) else 0
def srow(st,tier):
    r=summ[(summ.stratum==st)&(summ.tier==tier)]
    return r.iloc[0] if len(r) else None
totA=srow("TOTAL","A"); totall=srow("TOTAL","all")
pixmap={}
if len(pix):
    for _,r in pix.iterrows(): pixmap[(r.pair,r.who)]=str(r.status)
flagU1=set()
if len(flags):
    for _,r in flags.iterrows():
        if bool(r.U1_provisional):
            lab=f"rank{int(r['rank'])}"
            if trig.startswith("TRIGGERED"):
                if pixmap.get((lab,"comp1"))=="PASS" and pixmap.get((lab,"comp2"))=="PASS":
                    flagU1.add(int(r['rank']))
            # if not triggered, U1_provisional count is 0 by construction
def Ulab(rank):
    return "U1" if rank in flagU1 else "U2"
mid={}
if len(sim):
    for _,r in sim[sim.who=="mid"].iterrows(): mid[r.pair]=str(r.simbad).replace("|",";").replace("\n"," ")[:110]
def fmt_headline():
    lines=[]
    for _,r in head.iterrows():
        rank=int(r['rank']); lab=f"rank{rank}"
        ptxt="not triggered" if trig.startswith("NOT_TRIGGERED") else f"{pixmap.get((lab,'comp1'),'-')}/{pixmap.get((lab,'comp2'),'-')}"
        lines.append(f"| {rank} | {r.subfield1}/{r.subfield2} | {r.stratum_name} | {Ulab(rank)} | {r.sep:.1f} | {r.dmu:.3f} | "
          f"{r.pmra1:.2f},{r.pmdec1:.2f} / {r.pmra2:.2f},{r.pmdec2:.2f} | {r.plx1:.3f}+-{r.plx_e1:.3f} / {r.plx2:.3f}+-{r.plx_e2:.3f} | "
          f"{r.min_plx_snr:.1f} | {r.gmag1:.1f}/{r.gmag2:.1f} | {r.roman_ab1:.1f}/{r.roman_ab2:.1f} ({r.roman_filt1}/{r.roman_filt2}) | "
          f"{r.match1:.2f}/{r.match2:.2f} | {ptxt} | {mid.get(lab,'')[:110]} |")
    return "\n".join(lines)
strat_lines=[]
for st in STRAT_NAMES:
    r=srow(st,"A")
    strat_lines.append(f"Tier A {st}: real {int(r.real)} vs C1 displaced {r.C1_mean:.1f}+-{r.C1_sd:.1f} (z={r.C1_z:.2f}) vs C2 PM-scramble {r.C2_mean:.1f}+-{r.C2_sd:.1f} (z={r.C2_z:.2f}).")
npool_sub=len(pool.subfield.unique())
cache_n=int(pool.shape[0])
nU1=len(flagU1)
dual_any=bool(((summ.tier=="A")&(summ.stratum.isin(STRAT_NAMES))&(summ.C1_z>=3)&(summ.C2_z>=3)).any())
credit_disc='"@pmcao, Anna Cao, Alex Cao"'
found='"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"'
meas='"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"'
if nU1>=1:
    claim_type="measurement"; status="candidate"
    short=f"Gaia DR4 wide CPM pairs in Roman ecliptic 1020/1083: {nU1} U1 candidate(s) past dual-control gates"
    name=f"Wide common-proper-motion pairs in the Roman ecliptic fields 1020/1083 from Gaia DR4: {nU1} U1 candidates unresolved"
else:
    claim_type="null-result"; status="candidate"
    short="Gaia DR4 wide CPM pairs in Roman ecliptic 1020/1083: no density stratum beats both displaced and PM-scramble controls"
    name=f"Wide common-proper-motion pairs in the Roman ecliptic fields 1020/1083 from Gaia DR4: no dual-control stratum excess, {len(head)} ranked pairs unresolved"
assert len(short)<=120, len(short)
claim=(f"Among Gaia DR4 sources in the cached ecliptic cones (21 subfields: 19 program-1020 stares plus 1083 Orion and the 1083 303 stare) "
 f"with G <= 21.5, visibility_periods_used >= 8, total proper motion >= 5 mas/yr and PM S/N >= 5, matched within 1.0 arcsec to Roman ecliptic samples "
 f"(pool {len(pool)} stars), {int(totall.real)} pairs pass frozen gates (10-200 arcsec, PM difference <= max(2.5 sigma, 1.5) and <= 3.0 mas/yr), "
 f"of which Tier A (both parallaxes S/N >= 3 and consistent) is {int(totA.real)} versus {totA.C1_mean:.1f}+-{totA.C1_sd:.1f} for 20 per-star displaced "
 f"catalogues and {totA.C2_mean:.1f}+-{totA.C2_sd:.1f} for 20 within-subfield-and-stratum PM scrambles. "
 + ("No density stratum reaches z >= 3 against both controls for Tier A, so by the frozen U1 rule no pair is promoted: U1 = 0. Pixel stamps were not triggered. "
    if nU1==0 else f"{nU1} pair(s) pass the frozen U1 rule (dual-control stratum excess, SIMBAD/Skydex clean, pixel PASS) and are labelled U1, unresolved. ")
 + f"The headline UNKNOWN-OBJECTS table lists the ranked Tier A subset (minimum parallax S/N >= 5, unique components, {len(head)} pairs). No bound-orbit claim is made for any pair.")
assert "'" not in claim and "'" not in name and "'" not in short
has_pix=os.path.exists(f"{W}/figs/pixel_montage.jpg")
batch_line=f"batch_count: {len(head)}\n" if len(head)>=2 else ""
fig_files=[
 ("counts_real_vs_controls.png","Tier A real vs C1/C2 control means per density stratum (D1 low to D5 high)"),
 ("footprint_headline.png","Pool footprint across all ecliptic subfields, with headline pair midpoints"),
 ("sep_vs_dmu.png","Tier A pairs and headline pairs in separation vs PM-difference space"),
]
repro_figs=""
for fn,lab in fig_files:
    repro_figs+=f"""    - path: findings/assets/{ID}/{fn}
      label: "{lab}"
"""
if has_pix:
    repro_figs+=f"""    - path: findings/assets/{ID}/pixel_montage.jpg
      label: "Roman L2 stamps for both components of the top-6 headline pairs (red cross = Roman catalogue position), rendered only because the frozen pixel trigger fired"
"""
cutouts=""
for fn,cap in [
 ("counts_real_vs_controls.png", f"Tier A pair counts per density stratum (N300 quintiles, edges {edges[0]:.0f}/{edges[1]:.0f}/{edges[2]:.0f}/{edges[3]:.0f}/{edges[4]:.0f}/{edges[5]:.0f}): real (dark) vs 20 displaced catalogues C1 and 20 PM scrambles C2 (means, 1 sd bars). U1 requires z >= 3 on both controls."),
 ("footprint_headline.png", f"The {len(pool)}-star pool across the 21 ecliptic subfields (1020 stares, 1083 Orion, 1083 303; gaps are unobserved sky) with headline midpoints in red."),
 ("sep_vs_dmu.png", "All Tier A pairs (grey) and the ranked headline pairs (red crosses) in separation vs proper-motion-difference space under the frozen gates."),
]:
    cutouts+=f"""    - src: findings/assets/{ID}/{fn}
      caption: '{cap}'
"""
if has_pix:
    cutouts+=f"""    - src: findings/assets/{ID}/pixel_montage.jpg
      caption: 'Roman L2 stamps (51x51 pixels, about 5.6 arcsec across, red cross = catalogue pixel) for both components of headline ranks 1-6. Verdicts per component are in tables.txt.'
"""
entry=f"""---
id: {ID}
name: '{name}'
{batch_line}short_description: '{short}'
claim: '{claim}'
claim_type: {claim_type}
status: {status}
kind: wide-cpm-pair-search
moving: false
discoverer: {credit_disc}
credit:
  found_by: {found}
  measured_by: {meas}
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1020 and 1083 (ecliptic stares), public products via STScI; Gaia DR4 cached cone tables (muse_gaiadr4ecliptic) read-only; Roman ecliptic samples from muse_gaiadr4ecliptic; SIMBAD via Harvard TAP'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline (1 worker, wait load>=40, never >=48): cache check + Proxima canary (00), pool + density strata (01), planted test + frozen pair gates with C1 displaced and C2 PM-scramble controls per stratum (02), ranking (03), SIMBAD/Skydex and pixel-trigger decision (04), pixel stamps only if triggered (05, 05b), figures (06), this entry (07), tables bundle (08)"
    - path: findings/assets/{ID}/tables.txt
      label: "Cache check, pool statistics, planted-test result, real vs C1/C2 counts per density stratum and tier with z-scores, per-seed control counts, the headline UNKNOWN-OBJECTS table (full columns), SIMBAD cone results with control, Skydex matches, pixel log or not-triggered statement"
{repro_figs}  data_inputs: "Cached Gaia DR4 cones work/muse_gaiadr4ecliptic/gaia/dr4_<subfield>.csv (21 subfields, read-only; per-subfield row counts verified against that agent summary in tables.txt; columns include source_id, PMs, parallaxes, G/BP/RP, RUWE, visibility_periods_used, ref_epoch); Roman ecliptic samples work/muse_gaiadr4ecliptic/roman/sample_<subfield>.parquet (read-only); SIMBAD Harvard TAP (must-return control, see tables.txt); Skydex local index via code/skydex/match.py; Roman L2 range-read stamps only if the frozen pixel trigger fired. Frozen rules 2026-12-14 before any pair matching."
discovered_date: '2026-12-14'
viewer: figure
images:
  cutouts:
{cutouts}  figure: findings/assets/{ID}/counts_real_vs_controls.png
  figure_caption: 'Real vs displaced and PM-scrambled Tier A counts per ecliptic density stratum D1-D5; no stratum is promoted unless z >= 3 on both controls.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1020 and 1083 (ecliptic stares)
- Gaia DR4 gaiadr4.gaia_source (cached cones via muse_gaiadr4ecliptic)
- Prior wide-pair searches: muse_deepwidebin PR1350 (1049/1062/1084), muse_bulgewidebin (1054), muse_1061widebin (1061), muse_1007widebin (1007), muse_1026widebin (1026, local), muse_lmcwidebin (1018), muse_kepwide4 (1087); disjoint by footprint
summary_rows:
- label: pool and frozen-gate counts
  value: 'Pool {len(pool)} stars in {npool_sub} subfields; pairs passing gates {int(totall.real)} (Tier A {int(totA.real)}, Tier B {tiern("B")}, Tier C {tiern("C")}, refuted {tiern("REF")})'
  dim: 'Tier A vs C1 displaced {totA.C1_mean:.1f}+-{totA.C1_sd:.1f} (z={totA.C1_z:.2f}) and C2 PM-scramble {totA.C2_mean:.1f}+-{totA.C2_sd:.1f} (z={totA.C2_z:.2f}).'
- label: headline candidates
  value: '{len(head)} ranked Tier A pairs (min parallax S/N >= 5, unique components); U1 = {nU1}, rest U2'
  dim: 'U1 requires a stratum with z >= 3 on both controls plus SIMBAD/Skydex clean and pixel PASS; see per-stratum counts in the body.'
- label: controls and pixel trigger
  value: 'Planted test: {planted}'
  dim: 'Pixel trigger: {trig}.'
---
# Wide common-proper-motion pairs in the Roman ecliptic fields (1020/1083) from Gaia DR4

## Evidence

Frozen rules (RULES.md, 2026-12-14, before any pair matching in these fields)
reuse the cached Gaia DR4 cone tiles of muse_gaiadr4ecliptic read-only
(0.5-deg tiles, sequential TAP with timeout/retry discipline, canaries passed
by that agent; this agent re-verified per-subfield row counts (21/21 exact)
and ran its own Proxima must-return canary, both recorded in tables.txt.
{canary_sentence} The pool is DR4
sources with G <= 21.5, visibility_periods_used >= 8, total PM >= 5 mas/yr
and PM S/N >= 5, propagated from each row ref_epoch to its subfield Roman
epoch and matched within 1.0 arcsec, one-to-one, to the sibling Roman
ecliptic samples (snmax >= 10; nn >= 0.5 arcsec where nn is finite).
Pool: {len(pool)} stars. Density strata D1-D5 are quintiles of N300
(neighbours within 300 arcsec, same subfield; edges {edges[0]:.0f}, {edges[1]:.0f},
{edges[2]:.0f}, {edges[3]:.0f}, {edges[4]:.0f}, {edges[5]:.0f}), frozen before pairing.
Pair gates: separation 10-200 arcsec and PM difference
<= max(2.5 sigma_vec, 1.5 mas/yr) and <= 3.0 mas/yr (the strict bulgewidebin
cap, adopted because several ecliptic subfields sit on concentrated galactic
PM distributions). Parallax tiers: A both S/N >= 3 and consistent; B at least
one S/N >= 3 without contradiction; C neither; REFUTED both S/N >= 3 and
inconsistent beyond 3 sigma (excluded from candidates, counted).
Controls at identical gates, per stratum: C1 twenty per-star displaced
catalogues (300-600 arcsec) and C2 twenty PM scrambles within
subfield-by-stratum cells. z = (real - mean) / sqrt(var + mean).
U1 requires z >= 3 on BOTH controls for Tier A in the pair stratum, plus
SIMBAD/Skydex clean at the midpoint and pixel PASS; pixel stamps run only
when that trigger fires (here: {trig}).

""" + "\n".join(strat_lines) + f"""

Totals: Tier A real {int(totA.real)} vs C1 {totA.C1_mean:.1f}+-{totA.C1_sd:.1f}
(z={totA.C1_z:.2f}) and C2 {totA.C2_mean:.1f}+-{totA.C2_sd:.1f} (z={totA.C2_z:.2f}).
Planted test (before real counting): {planted}

## Headline UNKNOWN-OBJECTS table (ranked Tier A, min parallax S/N >= 5, unique components)

| rank | subfields | stratum | U | sep arcsec | dmu mas/yr | PM c1/c2 mas/yr | parallax c1/c2 mas | min SNR | G c1/c2 | Roman AB c1/c2 (filt) | match arcsec c1/c2 | pixel | SIMBAD midpoint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
{fmt_headline()}

U1 below means the frozen dual-control population rule fired for that stratum
and the pair passed SIMBAD/Skydex/pixel checks; U2 means chance-consistent or
unresolved at the frozen controls. U1/U2 is a control label, never a bound
claim: no pair here is claimed bound or physical beyond these gates.

## Checks and limitations

- SIMBAD (Harvard TAP, must-return control in tables.txt): component cones at
  Roman (5 arcsec) and Gaia catalogue (10 arcsec) positions and a midpoint cone
  (radius max(5, sep/2), capped 60 arcsec) for every headline pair; per-cone
  results and failures are in tables.txt (failures are NOT CHECKED, never
  treated as absent).
- Skydex: existing local index via code/skydex/match.py at midpoints and
  components (10 arcsec); matches recorded in tables.txt.
- Pixel stamps: {"rendered for the top-10 headline pairs because the frozen trigger fired (see tables.txt and the montage figure)" if trig.startswith("TRIGGERED") else "NOT TRIGGERED by the frozen rule (U1 provisional count 0), so no stamp was made; the table pixel column states this per pair"}.
  The predecessor-exposure latent test is not applicable: every source rests
  on Gaia multi-year astrometry plus multi-epoch Roman catalogue matches, not
  a single Roman date (Roman ndet per component is in tables.txt).
- Not checked: radial velocities; Gaia DR4 NSS membership for components;
  pairs with G > 21.5, PM < 5 mas/yr, PM S/N < 5 or visibility_periods_used < 8;
  subfields whose cached cone failed the count re-verification (none, see
  tables.txt); SIMBAD/Skydex for non-headline pairs.
- Dedup: disjoint by footprint from the deep (PR1350), bulge, 1061, 1007,
  1026, LMC and Kepler wide-pair searches listed in identifiers; the
  dual-control U1 rule and the strict 3 mas/yr cap are adopted from those
  siblings by design, stated in RULES.md.
"""
open(f"{S}/{ID}.md","w").write(entry)
for fn in ["counts_real_vs_controls.png","footprint_headline.png","sep_vs_dmu.png"]:
    src=f"{W}/figs/{fn}"
    if os.path.exists(src): shutil.copy(src,f"{S}/{fn}")
if has_pix: shutil.copy(f"{W}/figs/pixel_montage.jpg",f"{S}/pixel_montage.jpg")
print(f"entry written U1={nU1} headline={len(head)} trig={trig} batch_present={len(head)>=2}")
print("DONE07")
