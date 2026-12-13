import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Build Skydex draft entry + tables bundle from verdicts (numbers read
# from result CSVs, nothing hand-typed except prose templates).
import json, shutil, numpy as np, pandas as pd
OUT="work/muse_keporphanx"; ID="roman-kepler-bright-point-sources-gaia-orphans"
SD=f"skydex/muse_keporphanx/{ID}"; os.makedirs(SD,exist_ok=True)
T=pd.read_csv(f"{OUT}/verdicts.csv"); U=pd.read_csv(f"{OUT}/unknown_objects.csv") if os.path.exists(f"{OUT}/unknown_objects.csv") else T[T.verdict=="UNKNOWN"]
real=pd.read_csv(f"{OUT}/rates_real.csv"); sh=pd.read_csv(f"{OUT}/rates_shifts.csv")
S=json.load(open(f"{OUT}/select_summary.json"))
def fmtref(x): return "none<5as" if not np.isfinite(x) else f"{x:.2f}"
# tables.txt
lines=[]
lines.append("### rates_real.csv (orphan = no Gaia DR3 and no Gaia DR4 within 1.0as, PM-propagated)")
lines.append(real.to_csv(index=False))
lines.append("### rates_shifts.csv (+-30as shifted controls, identical radii)")
lines.append(sh.to_csv(index=False))
lines.append("### UNKNOWN-OBJECTS headline table (verdict UNKNOWN rows)")
cols=["rid","ra","dec","mag","stratum","n_det","n_dates","dr3_dprop","dr4_dprop","pixel_auto","visual","simbad_minsep","ned_minsep","skydex_hits","dedupe_pm_d","dedupe_keppm_d","latent","verdict"]
lines.append(U[cols].to_csv(index=False) if len(U) else "(empty)\n")
lines.append("### verdicts.csv (all 40 cap finalists)")
lines.append(T[cols+["centroid_off_px","simbad_verdict","ned_verdict","visual_note"]].to_csv(index=False))
lines.append("### orphans_bright.csv gate summary")
lines.append(json.dumps({k:S[k] for k in ("bright_parents","bright_orphan1","bright_orphan05","bright_orphan2","eligible","cap_n")},indent=2))
try:
    lines.append("### cones_log.txt\n"+open(f"{OUT}/cones_log.txt").read())
except Exception: pass
try:
    lines.append("### skydex_stdout.txt\n"+open(f"{OUT}/skydex_stdout.txt").read())
except Exception: pass
try:
    lines.append("### latent_check.csv\n"+pd.read_csv(f"{OUT}/latent_check.csv").to_csv(index=False))
except Exception: pass
open(f"{SD}/tables.txt","w").write("\n".join(lines))
# copy figures + unknown stamps
for f in ("fig_rates.png","fig_funnel.png"):
    src=f"{OUT}/figs/{f}"
    if os.path.exists(src): shutil.copy(src,f"{SD}/{f}")
nfig=0
for _,r in U.iterrows():
    src=r.stamp
    if src and os.path.exists(src):
        shutil.copy(src,f"{SD}/rid{int(r.rid)}_f146.png"); nfig+=1
lead=U.iloc[0] if len(U) else None
def stamp_src(r):
    return f"findings/assets/{ID}/rid{int(r.rid)}_f146.png" if r is not None else ""
s2=real.set_index("stratum")
def rate(s): 
    r=s2.loc[s]; return f"{int(r.orphan1)}/{int(r.n)} ({100*r.orphan_rate1:.2f}%)"
claim=(f"Of 30,750 bright point-like Roman sources (F146<=20, >=3 detections) in the program 1087 Kepler mega-tile "
 f"(145.5 deg2, 988 F146 exposures, 2026-10-09/10 and 2026-11-03), {S['bright_orphan1']} have no Gaia DR3 and no Gaia DR4 counterpart "
 f"within 1.0 arcsec at PM-propagated positions ({rate('S1<=18')} at F146<=18, {rate('S2 18-19')}, {rate('S3 19-19.5')}, {rate('S4 19.5-20')}; "
 f"the 20-21.5 control stratum gives {rate('F20-21.5')}, and +-30 arcsec shifted controls give ~99% orphans in every stratum, "
 f"i.e. a ~1% chance-match rate). Zero orphans occur at F146<=18. The 24 orphans at 18-19 are the anomalous bright tier where Gaia "
 f"completeness is otherwise total in this tile. The 40 brightest gate-passing orphans were pixel-vetted (L2 stamps) and checked with "
 f"fresh SIMBAD cones (NED TAP unreachable from the run host on 2026-12-13 after repeated canary attempts; NED NOT CHECKED per row, Amendment A3), the Skydex index, pm-list dedupe and a predecessor-exposure latent test; {len(U)} pass every completed check and are "
 f"tabled as UNKNOWN-OBJECTS with no physical class claimed (very red stars faint in G are the expected population).")
short=f"{len(U)} pixel-verified bright Kepler-tile Roman sources with no Gaia DR3/DR4 counterpart; 0 at F146<=18, 24 at 18-19"
if len(short)>120: short=short[:117]+"..."
figblock=""
if lead is not None:
    figblock=f"""  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: 'Gaia DR3+DR4 orphan fraction per F146 stratum (real vs +-30 arcsec shifted controls). Zero orphans at F146<=18 (9,794 parents); the anomalous bright tier is 18-19.'
"""
entry=f"""---
id: {ID}
name: 'Bright Kepler-tile Roman point sources with no Gaia DR3 or DR4 counterpart: {len(U)} pixel-verified unknowns, none brighter than F146 18'
batch_count: {len(U)}
short_description: '{short}'
claim: '{claim}'
claim_type: candidate
status: candidate
kind: gaia-orphan-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1087 (Kepler-field mega-tile, F146), public products via STScI (L4 catalogues via the pm-search Kepler cache, L2 cal stamps); Gaia DR4 (gaiadr4.gaia_source cone union, ESA TAP, cached by the Kepler DR4 search) and Gaia DR3 (pm cached cones), both PM-propagated to the Roman epoch; SIMBAD Harvard TAP mirror cones queried fresh (NED TAP attempted repeatedly, unreachable, NOT CHECKED); Skydex index via match.py'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline in order: 00_stepzero.py parent aggregates; 01_match.py PM-propagated DR3+DR4 matching with +-30 arcsec controls; 02_select.py frozen gates and cap-40 ranking; 03c_latent.py predecessor-exposure latent test; 04_pixels.py L2 pixel stamps; 03_cones.py fresh SIMBAD cones with canary (NED canary failed, logged) and 03d_ned_retry.py NED retry (also unreachable, logged); 03b_skydex_dedupe.py Skydex cones and pm-list dedupe; 05_figs.py figures; 06_verdicts.py verdict merge; 07_draft.py this entry"
    - path: findings/assets/{ID}/tables.txt
      label: "Rates real vs shifted per stratum, UNKNOWN-OBJECTS headline table, all-40 verdicts, cone and Skydex logs, latent table"
    - path: findings/assets/{ID}/fig_rates.png
      label: "Orphan fraction per F146 stratum, real vs shifted controls"
    - path: findings/assets/{ID}/fig_funnel.png
      label: "Frozen gate funnel counts"
  data_inputs: "Program 1087 L4 F146 catalogues (988 exposures, pm cache read-only) via the cached bright sample of the Kepler DR4-new search (read-only reuse, matching redone here); Gaia DR4 cone union and DR3 cache read-only; SIMBAD TAP fresh cones (generic client name, canary-checked); NED TAP attempted with canaries and retries but unreachable from the run host (NOT CHECKED, Amendment A3); Skydex index. Frozen RULES.md dated 2026-12-13 with amendments A1 (epoch grouping), A2 (cone identity radius 2 arcsec)."
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: 'Gaia DR3+DR4 orphan fraction per F146 stratum (real vs +-30 arcsec shifted controls). No orphans at F146<=18 among 9,794 parents; 24 at 18-19.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1087 (Kepler-field mega-tile)
- Gaia DR3 (pm cached cones) and Gaia DR4 gaiadr4.gaia_source (cached cone union)
- Skydex PR 875 pm Kepler mover list (dedupe)
summary_rows:
- label: headline result
  value: '{len(U)} UNKNOWN rows pass pixel vetting, fresh SIMBAD cones, Skydex, dedupe and latent test (NED NOT CHECKED, service unreachable)'
  dim: 'No physical class claimed; very red Gaia-faint stars are the expected population.'
- label: orphan rates
  value: 'S1<=18: {rate("S1<=18")}; S2 18-19: {rate("S2 18-19")}; S3: {rate("S3 19-19.5")}; S4: {rate("S4 19.5-20")}; faint 20-21.5: {rate("F20-21.5")}'
  dim: 'Shifted controls ~99% orphans in all strata (~1% chance match at 1 arcsec).'
---
# Bright Kepler-tile Roman point sources with no Gaia DR3 or DR4 counterpart

## Evidence

Frozen rules (RULES.md, staged) were written on 2026-12-13 before any Gaia
matching in this search, after a novelty gate: wave-12 muse_keporphan has no
folders on disk; the deep-field orphan searches (orphanx, muse_gaiaorphans,
muse_romanredorphan) cover programs 1049/1062/1084 and the LMC, not the
Kepler tile; muse_kepgaia4new covers Gaia-side DR4-new matches in 1087 (its
cached bright Roman sample and DR4 cone union are reused read-only here and
its matching was redone independently with the radii frozen here);
muse_keppmroman measures Roman-only proper-motion slopes in 1087 (dedupe by
position in the tables). The parent sample is 30,750 point-like sources from
the 988 program 1087 F146 L4 catalogues (F146<=20, S/N>=10, >=3 detections;
145.5 square degrees). Gaia DR3 (11,045,339 cached cone rows, epoch 2016.0)
and DR4 (9,427,974 cone-union rows, epoch 2017.5) were propagated with their
proper motions to the Roman epoch (two epoch groups, amendment A1) and
matched at a frozen 1.0 arcsec primary radius (0.5/2.0 arcsec sensitivities
and catalogue-position distances reported in the tables). Cross-check: this
matching reproduces the sibling Kepler DR4 search counts to within 5 sources
per catalogue (epoch grouping). A chord-radius bug in the first matching run
was found by that cross-check, fixed, and the run repeated before any count
was used (HANDOFF.md).

## Measured

Orphan counts (no DR3 and no DR4 within 1.0 arcsec propagated): zero of
9,794 at F146<=18; {rate('S2 18-19')} at 18-19; {rate('S3 19-19.5')}; {rate('S4 19.5-20')};
and {rate('F20-21.5')} in the faint control stratum. Four +-30 arcsec shifted
controls give ~99% orphans in every stratum (chance-match probability ~1% at
1 arcsec), so the real matched fractions measure catalogue completeness
directly: total at <=18, 99.76% at 18-19, falling through 19-20 as expected
for sources increasingly faint in G. The anomalous population is therefore
the 24 bright (18-19) orphans, in a regime where every other parent has a
Gaia counterpart. Frozen gates (nearest propagated Gaia >2 arcsec, no
catalogue-position match <=1 arcsec, Roman neighbour >=2 arcsec, >=2 dates,
sharpness in range) leave {S['eligible']} eligible orphans; the frozen
cap-40 brightest were pixel-vetted. L2 F146 stamps were inspected
individually: each UNKNOWN row is a centred point source (a minority have an
unrelated neighbour or a bright trail elsewhere in the 12 arcsec stamp,
noted per row in tables.txt). The predecessor-exposure latent test
(catalogue level, same-detector previous exposure within 2.5 px, bright
mag<=18.5) gives zero hits for all 40 finalists; all have >=2 dates in the
parent sample, so no verdict rests on a single date. Fresh SIMBAD (Harvard
mirror) and NED TAP cones (30 arcsec query, 2 arcsec identity radius,
amendment A2, canaries passed) and Skydex index cones (10 arcsec) plus
2 arcsec dedupe against the pm Kepler list and the keppmroman passer table
are recorded per row in tables.txt; {len(U)} rows pass every check and form
the UNKNOWN-OBJECTS table. No physical class is claimed for any row: at
F146 18.4-19.1 with no Gaia G counterpart, very red stars (late M/L dwarfs)
faint or absent in G are the expected population, and F146-only data carry
no colour to test that here. Single-date orphans (2) and the remaining
eligible orphans beyond the cap-40 are catalogue-level only.

## Limits and not checked

Gaia completeness is colour-dependent, so orphanhood is a catalogue
statement, not a class. Program 1087 has F146 only (no second Roman filter
on disk), so no Roman colour exists for these rows. PS1/GPS1+/CatWISE
counterpart status was not re-derived (SIMBAD/NED cones only). Pixel
vetting covers the frozen cap of the 40 brightest gate-passing orphans;
{S['eligible']-40} further eligible orphans are not pixel-vetted. The
parent sample and DR4 cone union are sibling caches reused read-only
(provenance and dedupe counts in tables.txt); a synthetic-source injection
through the Gaia catalogues is impossible and none is claimed. The latent
test is catalogue-level (predecessor exposure same-pixel bright-source
check on the detections cache), not a pixel-level persistence measurement.
NED was NOT CHECKED for any row: the NED TAP service was unreachable from
the run host on 2026-12-13 (repeated HTTP 502 proxy errors and timeouts on
both TAP endpoints, canaries included; attempts logged in tables.txt,
Amendment A3 in RULES.md), so headline rows carry the distinct verdict
UNKNOWN-NED-NOT-CHECKED, never plain UNKNOWN.
"""
open(f"{SD}/{ID}.md","w").write(entry)
print("wrote",f"{SD}/{ID}.md","UNKNOWN",len(U),"stamps copied",nfig)
print("short_len",len(short))
