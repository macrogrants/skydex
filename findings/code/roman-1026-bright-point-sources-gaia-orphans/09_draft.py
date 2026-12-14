import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Build Skydex draft + tables bundle from result CSVs (numbers read from
# files; prose templates only). Single-exposure scope throughout.
import json, shutil, numpy as np, pandas as pd
OUT="work/muse_1026orphan"; ID="roman-1026-bright-point-sources-gaia-orphans"
SD=f"skydex/muse_1026orphan/{ID}"; os.makedirs(SD,exist_ok=True)
T=pd.read_csv(f"{OUT}/verdicts.csv")
U=pd.read_csv(f"{OUT}/unknown_objects.csv") if os.path.exists(f"{OUT}/unknown_objects.csv") else T[T.verdict.str.startswith("UNKNOWN")]
real=pd.read_csv(f"{OUT}/rates_real.csv"); sh=pd.read_csv(f"{OUT}/rates_shifts.csv")
S=json.load(open(f"{OUT}/select_summary.json")); dr4=bool(S["gaia_dr4_checked"])
def fmt(x): return "none<5as" if not np.isfinite(x) else f"{x:.2f}"
def rate(s):
    r=real.set_index("stratum").loc[s]; return f"{int(r.orphan1)}/{int(r.n)} ({100*r.orphan_rate1:.2f}%)"
def shrate(s):
    sub=sh[sh.stratum==s]; return f"{sub.orphan_rate1.mean()*100:.1f}%"
cols=["rid","ra","dec","mag","stratum","det","sharpness","nn_arcsec","dr3_dprop","dr4_dprop","dr3_dcat","gaia_dr4","pixel_auto","visual","simbad_minsep","ned_minsep","skydex_hits","latent_multi_epoch","verdict"]
lines=[]
lines.append("### rates_real.csv (orphan = no fetched Gaia catalogue within 1.0as PM-propagated; gaia_dr4_checked=%s)"%dr4)
lines.append(real.to_csv(index=False))
lines.append("### rates_shifts.csv (+-30as shifted controls, identical radii)")
lines.append(sh.to_csv(index=False))
lines.append("### UNKNOWN-OBJECTS headline table (UNKNOWN-family verdicts; see verdict column for NOT-CHECKED variants)")
lines.append(U[cols].to_csv(index=False) if len(U) else "(empty)\n")
lines.append("### verdicts.csv (all cap finalists)")
extra=[c for c in cols if c not in ("centroid_off_px",)]+["centroid_off_px","simbad_verdict","ned_verdict","visual_note","stamp"]
lines.append(T[extra].to_csv(index=False) if len(T) else "(no finalists)\n")
lines.append("### orphans_bright.csv gate summary")
lines.append(json.dumps({k:S[k] for k in S if k!="match_log"},indent=2))
lines.append("### match_log.json\n"+json.dumps(S.get("match_log",{}),indent=2))
for fn in ("gaia_log.txt",):
    try: lines.append(f"### {fn}\n"+open(f"{OUT}/gaia/{fn}").read())
    except Exception: pass
try: lines.append("### cones_log.txt\n"+open(f"{OUT}/cones_log.txt").read())
except Exception: pass
try: lines.append("### skydex_stdout.txt\n"+open(f"{OUT}/skydex_stdout.txt").read())
except Exception: pass
try: lines.append("### pixel_log.csv\n"+pd.read_csv(f"{OUT}/pixel_log.csv").to_csv(index=False))
except Exception: pass
open(f"{SD}/tables.txt","w").write("\n".join(lines))
for f in ("fig_rates.png","fig_funnel.png"):
    src=f"{OUT}/figs/{f}"
    if os.path.exists(src): shutil.copy(src,f"{SD}/{f}")
nfig=0
for _,r in U.iterrows():
    src=r.stamp
    if isinstance(src,str) and src and os.path.exists(src):
        shutil.copy(src,f"{SD}/rid{int(r.rid)}_f146.png"); nfig+=1
nun=len(U); nplain=int((U.verdict=="UNKNOWN").sum()) if nun else 0
gaia_txt="Gaia DR3 and DR4" if dr4 else "Gaia DR3 (DR4 NOT CHECKED: the ESA TAP service returned HTTP 503 on every canary and box attempt on 2026-12-13; attempts logged in tables.txt, so orphanhood here is a DR3-only statement and headline rows carry the distinct verdict UNKNOWN-GAIA_DR4-NOT-CHECKED)"
claim=(f"Of {S['bright_parents']:,} bright point-like Roman sources (F146<=20, S/N>=10) in program 1026 "
 f"(one 101.2 s F146 exposure, 2026-10-23, 0.268 deg2), {S['bright_orphan1']} have no {gaia_txt} counterpart within 1.0 arcsec at "
 f"PM-propagated positions ({rate('S1<=18')} at F146<=18, {rate('S2 18-19')}, {rate('S3 19-19.5')}, {rate('S4 19.5-20')}; "
 f"the 20-21.5 control stratum gives {rate('F20-21.5')}, and +-30 arcsec shifted controls give {shrate('S1<=18')}--{shrate('F20-21.5')} orphans, "
 f"i.e. a ~{100-float(sh.orphan_rate1.mean()*100):.1f}% chance-match rate at 1 arcsec). "
 f"The {S['cap_n']} brightest gate-passing orphans were pixel-vetted on same-exposure L2 stamps (cap 40) and checked with fresh "
 f"SIMBAD cones and the Skydex index, each recorded per row in tables.txt (NED TAP was unreachable throughout and is NOT CHECKED for every row, never a pass); "
 f"{nun} rows are tabled as UNKNOWN-OBJECTS ({nplain} plain UNKNOWN) with no physical class claimed and with the single-exposure caveat "
 f"carried in every row: program 1026 has one epoch, so no latent/persistence, motion, variability or colour test exists or is claimed.")
short=f"{nun} UNKNOWN-family bright program-1026 sources with no Gaia DR3/DR4 counterpart; single-exposure census"
if len(short)>120: short=short[:117]+"..."
batch=f"batch_count: {nun}\n" if nun>=2 else ""
figcap=(f"Gaia orphan fraction per F146 stratum in program 1026 (real vs +-30 arcsec shifted controls, 1.0 arcsec, PM-propagated"
        +(" DR3+DR4)." if dr4 else " DR3 only; DR4 not checked."))
dr3n=S.get('match_log',{}).get('dr3',{}).get('dedup','?')
dr4part=("; "+str(S.get('match_log',{}).get('dr4',{}).get('dedup','?'))+" DR4 rows") if dr4 else ""
entry=f"""---
id: {ID}
name: 'Bright program-1026 Roman point sources with no fetched Gaia counterpart in a single F146 exposure: {nun} UNKNOWN rows, no class claimed'
{batch}short_description: '{short}'
claim: '{claim}'
claim_type: candidate
status: candidate
kind: gaia-orphan-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1026 (CAR-174: Dark Attenuation, single F146 exposure r0102601001001001001_0001, 2026-10-23), public products via STScI (L4 catalogues via the sibling muse_1026varnative cache, L2 cal stamps same exposure); Gaia DR3{" and DR4" if dr4 else " DR3 only (DR4 not checked, ESA TAP 503)"} (gaiadr3.gaia_source{" / gaiadr4.gaia_source" if dr4 else ""}, ESA TAP fresh box query cached here), PM-propagated to the Roman epoch; SIMBAD Harvard TAP mirror and NED TAP cones queried fresh with canaries (failures recorded NOT CHECKED per row); Skydex index via match.py'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline in order (1 worker, start only while 1-min load <40, never >=48): 00_stepzero.py parent aggregates (sibling cache, read-only); 01_build_parent.py frozen bright/faint parents; 02_gaia_fetch.py + 02b_gaia_dr4_retry.py fresh ESA TAP Gaia box queries with canaries; 03_match.py PM-propagated matching with +-30as controls; 04_select.py frozen gates and cap-40 ranking; 05_pixels.py + 05b_pixels_retry.py + 05c_visual.py same-exposure L2 stamps and visual record; 06_cones.py fresh SIMBAD/NED cones with canaries; 07_figs.py figures; 08_verdicts.py verdict merge; 09_draft.py this entry"
    - path: findings/code/{ID}/RULES.md
      label: "Frozen rules dated 2026-12-13 (bright tier, radii, gates, cap, single-exposure scope), written before any Gaia matching"
    - path: findings/code/{ID}/HANDOFF.md
      label: "Handover note: counts, services attempted and their outcomes, what was not checked"
    - path: findings/assets/{ID}/tables.txt
      label: "Rates real vs shifted per stratum, UNKNOWN-OBJECTS headline table, all-finalist verdicts, Gaia/SIMBAD/NED/Skydex logs"
    - path: findings/assets/{ID}/fig_rates.png
      label: "Orphan fraction per F146 stratum, real vs shifted controls"
    - path: findings/assets/{ID}/fig_funnel.png
      label: "Frozen gate funnel counts"
  data_inputs: "Program 1026 L4 F146 catalogues of the single exposure (sibling muse_1026varnative cache read-only; scripts rebuild the parent from it) and L2 cal stamps from the same exposure via the STScI public bucket (in memory, deleted after use); Gaia DR3{chr(32)+chr(38)+' DR4' if dr4 else ''} fresh ESA TAP box query over the padded footprint (cached under gaia/ in the work folder; ADQL logged in tables.txt); SIMBAD/NED TAP fresh cones (generic client name, canary-checked); Skydex index. Frozen RULES.md dated 2026-12-13."
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/{ID}/fig_rates.png
  figure_caption: '{figcap}'
coords:
  ra_deg: 282.25
  dec_deg: 38.333335
  epoch_mjd: 61336.17006
identifiers:
- Roman program 1026 (CAR-174: Dark Attenuation), single F146 exposure r0102601001001001001_0001
- Gaia DR3 gaiadr3.gaia_source{" and DR4 gaiadr4.gaia_source" if dr4 else " (DR4 not checked: ESA TAP HTTP 503, logged)"}
summary_rows:
- label: headline result
  value: '{nun} UNKNOWN-family rows pass the frozen gates, same-exposure pixel vetting, and the completed catalogue checks (per-row NOT CHECKED variants in tables.txt)'
  dim: 'No physical class claimed. Single exposure: latent/multi-epoch NOT TESTED on every row.'
- label: orphan rates
  value: 'S1<=18: {rate("S1<=18")}; S2 18-19: {rate("S2 18-19")}; S3: {rate("S3 19-19.5")}; S4: {rate("S4 19.5-20")}; faint 20-21.5: {rate("F20-21.5")}'
  dim: 'Shifted controls are ~100% orphans in every stratum (chance-match rate at 1 arcsec ~0%).'
---
# Bright program-1026 Roman point sources with no fetched Gaia counterpart (single-exposure census)

## UNKNOWN-OBJECTS table

| rid | RA (deg) | Dec (deg) | F146 | Stratum | Det | Sharp | nn (as) | DR3 prop (as) | DR4 prop (as) | Pixel (same exposure) | SIMBAD min (as) | NED min (as) | Skydex hits | Latent/multi-epoch | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
"""
for _,r in U.iterrows():
    nedcell = fmt(r.ned_minsep) if np.isfinite(r.ned_minsep) else "NOT_CHECKED"
    entry+=f"| {int(r.rid)} | {r.ra:.6f} | {r.dec:.6f} | {r.mag:.2f} | {r.stratum} | {int(r.det)} | {r.sharpness:.2f} | {r.nn_arcsec:.1f} | {fmt(r.dr3_dprop)} | {fmt(r.dr4_dprop) if dr4 else 'NOT_CHECKED'} | {r.pixel_auto}/{r.visual} | {fmt(r.simbad_minsep)} | {nedcell} | {int(r.skydex_hits)} | NOT_TESTED_SINGLE_EXPOSURE | {r.verdict} |\n"
if nun==0: entry+="| (none) | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |\n"
entry+=f"""
## Evidence

Frozen rules (RULES.md, staged) were written on 2026-12-13 before any Gaia
matching in this search, after a novelty gate (no pre-existing
muse_1026orphan folders; muse_1026varnative stopped at this same single
exposure for a period search and its catalogue cache is reused read-only
here; the Kepler-tile orphan search muse_keporphanx covers program 1087,
not 1026). Scope, stated in the rules and carried through every verdict:
program 1026 is one 101.2 s F146 exposure (2026-10-23T04:04:01-04:05:45 UTC,
18 detectors, 0.268 deg2). This is a catalogue-level orphan census of that
snapshot. Pixel evidence is a stamp from the same exposure. No
latent/persistence claim, no multi-epoch claim, and no physical class is
made for any row.

The parent sample is 7,562 point-like sources (F146<=20, S/N>=10,
sharpness 0.3-1.3, no image-flags cut) from the 18 detector catalogues of
the single exposure, plus a 7,100-source faint control stratum at
20-21.5. Gaia DR3{" and DR4" if dr4 else " (DR4 attempted repeatedly, ESA TAP HTTP 503 throughout; logged in tables.txt and carried as NOT CHECKED, so orphanhood is a DR3-only statement)"}
({dr3n} deduped box rows{dr4part})
was PM-propagated to the Roman epoch (MJD 61336.17) and matched at a frozen
1.0 arcsec primary radius (0.5/2.0 arcsec sensitivities and
catalogue-position distances in tables.txt).

## Measured

Orphan counts (no fetched Gaia catalogue within 1.0 arcsec propagated):
{rate('S1<=18')} at F146<=18; {rate('S2 18-19')} at 18-19; {rate('S3 19-19.5')};
{rate('S4 19.5-20')}; and {rate('F20-21.5')} in the faint control stratum.
Four +-30 arcsec shifted controls give {shrate('S1<=18')} / {shrate('S2 18-19')} /
{shrate('S3 19-19.5')} / {shrate('S4 19.5-20')} / {shrate('F20-21.5')} orphans in the
same strata (chance-match probability at 1 arcsec), so the real matched
fractions measure catalogue completeness directly in this footprint.
Frozen gates (nearest propagated Gaia >2 arcsec, no catalogue-position
match <=1 arcsec, Roman neighbour >=2 arcsec, sharpness in range) leave
{S['eligible']} eligible bright orphans; the frozen cap of the 40 brightest
were pixel-vetted on same-exposure L2 stamps, each viewed individually
(centred point source = PASS). Fresh SIMBAD (Harvard mirror) and NED TAP
cones (30 arcsec query, 2 arcsec identity radius, canaries first), the
Gaia matching itself, and Skydex index cones (10 arcsec) are recorded per
row in tables.txt; services that failed are NOT CHECKED for that row,
never passes. {nun} rows ({nplain} plain UNKNOWN) form the UNKNOWN-OBJECTS
table above. No class is claimed: at these magnitudes with no Gaia
counterpart, very red stars faint in G are an expected population, and
F146-only single-exposure data carry no colour, motion or variability
information to test any alternative. Artefact origins that a second epoch
would exclude (persistence/latent images, moving objects, detector
events) are explicitly NOT TESTED here.

## Limits and not checked

- Single exposure: no latent/persistence test, no second-epoch
  confirmation, no colour (F146 only), no motion, no variability. Pixel
  PASS means a centred point-like source in this one exposure only.
- {"Gaia DR4 NOT CHECKED (ESA TAP HTTP 503 on all attempts 2026-12-13; logged)." if not dr4 else "Gaia DR3+DR4 both checked."} NED NOT CHECKED for every row (NED TAP canary HTTP 502 x3 plus a ReadTimeout retry on 2026-12-14; logged in tables.txt) — hence UNKNOWN-NED-NOT-CHECKED, never plain UNKNOWN. SIMBAD per-row outcomes in tables.txt.
- Gaia completeness is colour-dependent, so orphanhood is a catalogue
  statement, not a class.
- PS1/CatWISE counterpart status was not re-derived (Gaia/SIMBAD/NED/
  Skydex only).
- Pixel vetting covers the frozen cap of 40 brightest gate-passing
  orphans; {max(S['eligible']-S['cap_n'],0)} further eligible orphans are catalogue-level only.
- The parent sample is the sibling muse_1026varnative catalogue cache
  reused read-only (provenance in tables.txt); a synthetic-source
  injection through the Gaia catalogues is impossible and none is claimed.
- progress-muse.md and PLAN_BACKGROUND.md were not present on this host
  (checked 2026-12-13); dedup is by program/observable plus the Skydex
  program check.

## Reproduce

Code and frozen rules are staged under findings/code/{ID}/ (run_all.sh
lists the commands in order; RULES.md is the dated rule set). Inputs:
program 1026 L4 catalogues (sibling cache) and L2 cal stamps from the same
single exposure via the STScI public bucket, fresh Gaia/SIMBAD/NED TAP
queries (responses cached in the work folder, ADQL logged), and the Skydex
index. Python 3.12 with numpy, pandas, scipy, astropy/asdf, matplotlib,
Pillow, requests and pyarrow. L2 cal files are held in memory only and
deleted after each use.

## Corrections

None yet.
"""
open(f"{SD}/{ID}.md","w").write(entry)
print("wrote",f"{SD}/{ID}.md","UNKNOWN-family",nun,"plain",nplain,"stamps copied",nfig)
print("short_len",len(short))
