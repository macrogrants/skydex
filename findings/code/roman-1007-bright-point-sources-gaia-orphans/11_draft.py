import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Build Skydex draft entry + tables bundle from verdicts (numbers read from
# result files; nothing hand-typed except prose templates).
import json, shutil, numpy as np, pandas as pd
OUT="work/muse_1007orphan"; ID="roman-1007-bright-point-sources-gaia-orphans"
SD=f"skydex/muse_1007orphan/{ID}"; os.makedirs(SD,exist_ok=True)
T=pd.read_csv(f"{OUT}/verdicts.csv")
U=pd.read_csv(f"{OUT}/unknown_objects.csv") if os.path.exists(f"{OUT}/unknown_objects.csv") else T[T.verdict=="UNKNOWN"]
real=pd.read_csv(f"{OUT}/rates_real.csv"); sh=pd.read_csv(f"{OUT}/rates_shifts.csv")
S=json.load(open(f"{OUT}/select_summary.json")); ML=S.get("match_log",{})
BL=json.load(open(f"{OUT}/build_log.json"))
def rate(s):
    r=real.set_index("stratum").loc[s]; return f"{int(r.orphan1)}/{int(r.n)} ({100*r.orphan_rate1:.2f}%)"
lines=[]
lines.append("### rates_real.csv (orphan = no Gaia DR3 and no Gaia DR4 within 1.0as, PM-propagated)")
lines.append(real.to_csv(index=False))
lines.append("### rates_shifts.csv (+-30as shifted controls, identical radii)")
lines.append(sh.to_csv(index=False))
cols=["rid","ra","dec","mag","stratum","n_det","n_exp","n_first","dr3_dprop","dr4_dprop","pixel_best_auto","pixel_first_auto","visual_best","visual_first","simbad_minsep","ned_minsep","skydex_hits","latent","latent_allfilter","verdict"]
lines.append("### UNKNOWN-OBJECTS headline table (UNKNOWN and UNKNOWN-NED-NOT-CHECKED rows)")
lines.append(U[[c for c in cols if c in U.columns]].to_csv(index=False) if len(U) else "(empty)\n")
lines.append("### verdicts.csv (all cap finalists)")
lines.append(T[[c for c in cols+["centroid_best_px","centroid_first_px","simbad_verdict","ned_verdict","visual_note"] if c in T.columns]].to_csv(index=False))
lines.append("### select_summary.json gate counts")
lines.append(json.dumps({k:S[k] for k in S if k!="match_log"},indent=2))
lines.append("### match_log.json ( incl C3 planted test )")
lines.append(json.dumps(ML,indent=2))
lines.append("### build_log.json (parent provenance)")
lines.append(json.dumps(BL,indent=2))
for fn,lab in [("cones_log.txt","cones_log.txt"),("skydex_stdout.txt","skydex_stdout.txt"),("latent_check.csv","latent_check.csv"),("latent_allfilter.csv","latent_allfilter.csv"),("pixel_visual.csv","pixel_visual.csv"),("dedupe.csv","dedupe.csv")]:
    p=f"{OUT}/{fn}"
    if os.path.exists(p):
        lines.append(f"### {lab}")
        lines.append(open(p).read() if fn.endswith(".txt") else pd.read_csv(p).to_csv(index=False))
open(f"{SD}/tables.txt","w").write("\n".join(lines))
for f in ("fig_rates.png","fig_funnel.png"):
    src=f"{OUT}/figs/{f}"
    if os.path.exists(src): shutil.copy(src,f"{SD}/{f}")
nfig=0; stamp_paths=[]
for _,r in U.iterrows():
    src=r.stamp_best
    if isinstance(src,str) and src and os.path.exists(src):
        dst=f"{SD}/rid{int(r.rid)}_f146.png"; shutil.copy(src,dst); nfig+=1
        stamp_paths.append(f"findings/assets/{ID}/rid{int(r.rid)}_f146.png")
n_unk=int((U.verdict=="UNKNOWN").sum()) if len(U) else 0
n_nednc=int((U.verdict=="UNKNOWN-NED-NOT-CHECKED").sum()) if len(U) else 0
ned_phrase="NED was checked with fresh cones on every headline row" if n_nednc==0 else "NED TAP was unavailable from the run host (canary failures logged in tables.txt) so NED is NOT CHECKED per affected row and those rows carry the distinct verdict UNKNOWN-NED-NOT-CHECKED, never plain UNKNOWN"
claim=(f"Of {S['bright_parents']} bright point-like Roman sources (F146<=20, at least 3 detections) in program 1007 "
 f"(17-pointing mosaic, 68 F146 exposures on one night (F146 block MJD {BL['mjd_min']:.2f} to {BL['mjd_max']:.2f}; the full 1007 night over all filters spans 0.568 d)), "
 f"{S['bright_orphan1']} have no Gaia DR3 and no Gaia DR4 counterpart within 1.0 arcsec at PM-propagated positions "
 f"({rate('S1<=18')} at F146<=18, {rate('S2 18-19')}, {rate('S3 19-19.5')}, {rate('S4 19.5-20')}; the 20-21.5 control stratum gives {rate('F20-21.5')}, "
 f"and +-30 arcsec shifted controls give about 99 percent orphans in every stratum, i.e. a roughly 1 percent chance-match rate). "
 f"The {S['cap_n']} brightest gate-passing orphans were pixel-vetted in L2 F146 stamps at the best detection and at a first-exposure "
 f"detection, checked with fresh SIMBAD and NED TAP cones, the Skydex index, position dedupe lists and a predecessor-exposure latent test; "
 f"{n_unk} rows pass every check as UNKNOWN ({n_nednc} further rows pass every completed check with NED NOT CHECKED) and are tabled as UNKNOWN-OBJECTS "
 f"with no physical class claimed (very red stars faint in G are the expected population).")
short=f"{len(U)} pixel-verified bright 1007 Roman sources with no Gaia DR3/DR4 counterpart within 1 arcsec (propagated)"
if len(short)>120: short=short[:117]+"..."
batch_line=f"batch_count: {len(U)}\n" if len(U)>=2 else ""
stamp_repro=""
for p in stamp_paths:
    stamp_repro+=f"    - path: {p}\n      label: \"L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)\"\n"
scripts_repro="".join([f"    - path: findings/code/{ID}/{fn}\n      label: \"{lab}\"\n" for fn,lab in [
 ("00_stepzero.py","Step-zero aggregates: inventory, cache sizes, cone coverage"),("01_fetch.py","Parent detections: sibling cache reuse or public-catalogue fallback fetch"),("02_build.py","Clustering of 1007 F146 detections into the parent sample"),("03_match.py","PM-propagated DR3+DR4 matching, shifted controls, coverage guard, C3 planted test"),("04_select.py","Frozen gates G1-G7, strata rates, cap-40 ranking"),("05_latent.py","Predecessor-exposure latent test (F146 sequence)"),("05b_allfilter_latent.py","All-filter predecessor-exposure latent test (Amendment A1)"),("06_pixels.py","L2 pixel stamps at best and first-exposure detections"),("07_cones.py","Fresh SIMBAD and NED TAP cones with canaries"),("08_skydex_dedupe.py","Skydex cones and position dedupe lists"),("09_figs.py","Figures"),("10_verdicts.py","Verdicts and UNKNOWN table"),("11_draft.py","This entry builder")]])
entry=f"""---
id: {ID}
name: 'Bright program 1007 Roman point sources with no Gaia DR3 or DR4 counterpart: {len(U)} pixel-verified unknowns'
{batch_line}short_description: '{short}'
claim: '{claim}'
claim_type: candidate
status: candidate
kind: gaia-orphan-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1007 (17-pointing mosaic, F146), public products via STScI (L4 catalogues via the sibling 1007pmroman detection cache read-only, L2 cal stamps); Gaia DR4 (gaiadr4.gaia_source cone union, ESA TAP, cached by the Kepler DR4 search) and Gaia DR3 (pm cached cones), both PM-propagated to the Roman epoch; SIMBAD Harvard TAP mirror and NED TAP cones queried fresh with canaries; Skydex index via match.py'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline in order (load gate before every step, 1 worker)"
{scripts_repro}    - path: findings/code/{ID}/RULES.md
      label: "Frozen rules dated 2026-12-13 before any Gaia matching, with dated amendments"
    - path: findings/code/{ID}/HANDOFF.md
      label: "Run log, provenance, faults and limitations"
    - path: findings/assets/{ID}/tables.txt
      label: "Rates real vs shifted per stratum, UNKNOWN-OBJECTS headline table, all-finalist verdicts, cone and Skydex logs, latent and dedupe tables, planted-test counts"
    - path: findings/assets/{ID}/fig_rates.png
      label: "Orphan fraction per F146 stratum, real vs shifted controls"
    - path: findings/assets/{ID}/fig_funnel.png
      label: "Frozen gate funnel counts"
{stamp_repro}  data_inputs: "Program 1007 L4 F146 catalogues (68 exposures, 1224 detector catalogues) via the sibling muse_1007pmroman detection cache read-only (fallback fetch in 01_fetch.py if absent); Gaia DR4 cone union and DR3 cache read-only, PM-propagated to the median Roman epoch; SIMBAD and NED TAP fresh cones (generic client name, canary-checked); Skydex index. Frozen RULES.md dated 2026-12-13."
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: 'Gaia DR3+DR4 orphan fraction per F146 stratum for program 1007 (real vs +-30 arcsec shifted controls).'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1007 (17-pointing mosaic)
- Gaia DR3 (pm cached cones) and Gaia DR4 gaiadr4.gaia_source (cached cone union)
- Skydex keporphanx Kepler-tile orphan table (dedupe, 2 arcsec)
summary_rows:
- label: headline result
  value: '{len(U)} UNKNOWN-family rows pass pixel vetting at two exposures, cones as completed, Skydex, dedupe and latent test'
  dim: 'No physical class claimed; very red Gaia-faint stars are the expected population.'
- label: orphan rates
  value: 'S1<=18: {rate("S1<=18")}; S2: {rate("S2 18-19")}; S3: {rate("S3 19-19.5")}; S4: {rate("S4 19.5-20")}; faint: {rate("F20-21.5")}'
  dim: 'Shifted controls about 99 percent orphans in all strata (about 1 percent chance match at 1 arcsec).'
---
# Bright program 1007 Roman point sources with no Gaia DR3 or DR4 counterpart

## Evidence

Frozen rules (RULES.md, staged) were written on 2026-12-13 before any Gaia
matching in this search, after a novelty gate: muse_keporphanx covers the
program 1087 Kepler mega-tile only (its UNKNOWN rows are deduped by
position here, never re-claimed); muse_1007pmroman measures Roman-only
proper-motion slopes using other programs as epochs (its F146 detection
cache for 1007 is reused read-only here as the parent-detection input,
with a self-contained fallback fetch in 01_fetch.py);
muse_1007varnative searches within-night variables and
muse_1007brightflux does bright-flux accounting (different observables).
Baseline audit (frozen in RULES.md): program 1007 alone spans 0.568 d over all filters (the F146 block used here spans {BL['span_d']:.3f} d),
so no Roman-only proper-motion baseline exists inside 1007; this search
therefore uses catalogue positions matched to Gaia DR3 and DR4 positions
PM-propagated to the median Roman epoch (one epoch group; the sub-day
spread is negligible at the frozen 1.0 arcsec radius). The planted-source
test C3 (500 DR4 sources planted at propagated positions and offset by
3 arcsec) is reported in tables.txt and had to pass before counts were used.

## Measured

Orphan counts (no DR3 and no DR4 within 1.0 arcsec propagated): {rate('S1<=18')} at
F146<=18; {rate('S2 18-19')} at 18-19; {rate('S3 19-19.5')} at 19-19.5; {rate('S4 19.5-20')} at
19.5-20; and {rate('F20-21.5')} in the faint control stratum. Four +-30 arcsec
shifted controls give about 99 percent orphans in every stratum (chance
matches about 1 percent at 1 arcsec), so the real matched fractions
measure catalogue completeness directly. Frozen gates (nearest propagated
Gaia >2 arcsec, no catalogue-position match <=1 arcsec, Roman neighbour
>=2 arcsec, at least 3 exposures including a first-exposure detection,
sharpness in range, inside DR4 cone coverage) leave {S['eligible']} eligible
orphans; the frozen cap-40 brightest were pixel-vetted. L2 F146 stamps at
the best detection and at a first-exposure detection were inspected
individually (both must pass): centred point source required, broad
latent footprints and spike or bleed morphology through the centre fail.
The predecessor-exposure latent test (same detector, previous F146
exposure, bright source within 2.5 px) is reported per row; {ned_phrase}.
Fresh SIMBAD (Harvard mirror) and NED TAP cones (30 arcsec query, 2 arcsec
identity radius, canaries), Skydex index cones (10 arcsec) and 2 arcsec
dedupe against the pm Kepler list, keppmroman passers, the keporphanx
UNKNOWN table and 1007pmroman passers if present are recorded per row in
tables.txt; {len(U)} rows pass every completed check and form the
UNKNOWN-OBJECTS table. No physical class is claimed for any row: at
F146<=20 with no Gaia G counterpart, very red stars faint or absent in G
are the expected population, and this F146-only search carries no colour.

## Limits and not checked

Gaia completeness is colour-dependent, so orphanhood is a catalogue
statement, not a class. The parent is F146 only (no colour from this
search). Program 1007 is a single night: there is no second-epoch Roman
confirmation and no Roman proper motion for any row (by the frozen
baseline audit). Latent predecessor tests run both within the F146 sequence and against
the immediately preceding exposure on the same detector in any filter
(sibling all-filter 1007 cache, Amendment A1); both outcomes are tabled
per row and both must pass for a headline row. PS1/GPS1+/CatWISE counterpart status was not re-derived
(SIMBAD/NED cones only). Pixel vetting covers the frozen cap of the 40
brightest gate-passing orphans; {max(S['eligible']-40,0)} further eligible orphans are
catalogue-level only. The parent detections and Gaia cone unions are
sibling caches reused read-only (provenance in tables.txt); a synthetic
injection through the Gaia catalogues is impossible and none is claimed
(the C3 planted test verifies the matching code, not catalogue completeness).
Rows failing the single-night repeat gate G5 are tabled in the work
products and never enter the headline table.
"""
open(f"{SD}/{ID}.md","w").write(entry)
print("wrote",f"{SD}/{ID}.md","UNKNOWN-family",len(U),"stamps",nfig)
print("short_len",len(short))
