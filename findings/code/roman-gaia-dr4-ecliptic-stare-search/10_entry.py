import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, shutil, textwrap
import pandas as pd, numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W="work/muse_gaiadr4ecliptic"
ID="roman-gaia-dr4-ecliptic-stare-search"
DRAFT=f"skydex/muse_gaiadr4ecliptic/{ID}"
os.makedirs(f"{DRAFT}/code", exist_ok=True)
os.makedirs(f"{DRAFT}/assets", exist_ok=True)
log=open(f"{W}/entry_log.txt","w")
def logmsg(s):
    print(s,flush=True); log.write(s+"\n"); log.flush()

def read_csv(p, **kw):
    try: return pd.read_csv(p, **kw)
    except Exception as e:
        logmsg(f"missing {p}: {e!r}"); return pd.DataFrame()

D=read_csv(f"{W}/dispositioned_shortlist.csv")
A=read_csv(f"{W}/candidates_A.csv")
C=read_csv(f"{W}/candidates_C.csv")
B=read_csv(f"{W}/vari_characterized.csv")
P=read_csv(f"{W}/pixel_results.csv")
MS=read_csv(f"{W}/match_stats.csv")
VS=read_csv(f"{W}/vari_stats.csv")
PL=read_csv(f"{W}/planted_test.csv")
SUM=open(f"{W}/summary_counts.txt").read() if os.path.exists(f"{W}/summary_counts.txt") else ""
unk_n=int(D.verdict.str.startswith("UNKNOWN").sum()) if len(D) and "verdict" in D else 0
logmsg(f"unknown candidates {unk_n}; shortlist {len(D)} A={len(A)} C={len(C)} B={len(B)} pixel={len(P)}")

# --- figures: copy + shrink to <=150KB, plus pixel montage
def shrink(src, dst, maxw=1000):
    im=Image.open(src).convert("RGB")
    if im.width>maxw:
        im=im.resize((maxw, int(im.height*maxw/im.width)))
    im.save(dst, optimize=True)
    while os.path.getsize(dst)>145000 and im.width>400:
        im=im.resize((int(im.width*0.8), int(im.height*0.8)))
        im.save(dst, optimize=True)
    return dst

figs={}
for name in ("fig_footprints_counts.png","fig_A_C_scatter.png"):
    src=f"{W}/figs/{name}"
    if os.path.exists(src):
        dst=f"{DRAFT}/assets/{name}"; shrink(src,dst); figs[name]=dst; logmsg(f"fig {name} {os.path.getsize(dst)} bytes")
# pixel montage (up to 12 stamps)
stamps=sorted(glob.glob(f"{W}/pixels/stamp_*.png"))
if stamps:
    sel=stamps[:12]
    fig,axes=plt.subplots(3,4,figsize=(8,6))
    for ax,path in zip(axes.ravel(), sel):
        im=Image.open(path); ax.imshow(im); ax.axis("off")
        ax.set_title(os.path.basename(path)[:38], fontsize=6)
    for ax in axes.ravel()[len(sel):]: ax.axis("off")
    fig.suptitle("Roman L2 pixel stamps for headline candidates (red cross = catalogue pixel)", fontsize=9)
    fig.tight_layout()
    mpath=f"{DRAFT}/assets/fig_pixel_stamps.png"
    fig.savefig(mpath, dpi=110); plt.close(fig)
    shrink(mpath, mpath)
    figs["fig_pixel_stamps.png"]=mpath; logmsg(f"montage {os.path.getsize(mpath)} bytes from {len(sel)} stamps")
else:
    logmsg("no pixel stamps for montage")

# --- tables bundle
bundle=[]
def add_section(title, txt):
    bundle.append(f"### {title}\n{txt}\n")
add_section("RULES.md (frozen 2026-12-13)", open(f"{W}/RULES.md").read())
add_section("summary_counts.txt", SUM)
for name,df in [("match_stats.csv",MS),("vari_stats.csv",VS),("planted_test.csv",PL),
                ("candidates_A_top100.csv",A.head(100)),("candidates_C_all.csv",C),
                ("vari_characterized_top100.csv",B.head(100) if len(B) else B),
                ("pixel_results.csv",P),("dispositioned_shortlist.csv",D)]:
    add_section(name, df.to_csv(index=False) if len(df) else "(empty)")
try:
    add_section("footprint_audit.csv", open(f"{W}/footprint_audit.csv").read())
except Exception: pass
try:
    add_section("tap_query_log_tail.txt", "\n".join(open(f"{W}/tap_query_log.txt").read().splitlines()[-120:]))
except Exception: pass
# cone cache manifest (names ALL query cache files; rebuilt by 02_cones.py / 06_vari.py)
man=[]
for p in sorted(glob.glob(f"{W}/gaia/*.csv")):
    try: n=sum(1 for _ in open(p))-1
    except Exception: n=-1
    man.append(f"{os.path.basename(p)}\t{n} rows")
for p in sorted(glob.glob(f"{W}/vari/*.csv")):
    try: n=sum(1 for _ in open(p))-1
    except Exception: n=-1
    man.append(f"vari/{os.path.basename(p)}\t{n} rows")
add_section("query_cache_manifest.txt (cached TAP cone/by-id CSVs in work gaia/ and vari/, rebuilt by 02_cones.py and 06_vari.py)", "\n".join(man))
_full="\n".join(bundle)
_parts=[]; _cur=[]; _n=0
for _ln in _full.splitlines(True):
    if _n+len(_ln)>300000 and _cur: _parts.append("".join(_cur)); _cur=[]; _n=0
    _cur.append(_ln); _n+=len(_ln)
if _cur: _parts.append("".join(_cur))
for _k,_pt in enumerate(_parts,1): open(f"{DRAFT}/assets/tables_bundle{_k}.txt","w").write(_pt)
try: os.remove(f"{DRAFT}/assets/tables_bundle.txt")
except OSError: pass
logmsg(f"bundle split1/2 bytes")

# --- copy code
code_files=["00_audit.py","01_inventory.py","02_cones.py","03_build303.py","04_roman_samples.py","05_match.py","06_vari.py","07_assemble.py","07b_pixels.py","08_disposition.py","09_figs.py","10_entry.py","common.py","pixlib.py"]
for f in code_files:
    src=f"code/muse_gaiadr4ecliptic/{f}"
    if os.path.exists(src): shutil.copy(src, f"{DRAFT}/code/{f}")
    else: logmsg(f"code missing {src}")
for _ra in (f"{W}/code_run_all.sh", "code/muse_gaiadr4ecliptic/run_all.sh"):
    if os.path.exists(_ra):
        shutil.copy(_ra, f"{DRAFT}/code/run_all.sh"); break

# --- entry text
def fmt(x, nd=3):
    try:
        if pd.isna(x): return "—"
        return f"{float(x):.{nd}f}"
    except Exception: return str(x)

unk=D[D.verdict.str.startswith("UNKNOWN")] if len(D) else D
notclaim=D[D.verdict.str.startswith("candidate-not-claimed")] if len(D) else D
def md_table(df, cols, limit=40):
    if not len(df): return "(none)"
    lines=["| "+" | ".join(cols)+" |","| "+" | ".join(["---"]*len(cols))+" |"]
    for _,r in df.head(limit).iterrows():
        vals=[]
        for c in cols:
            v=r.get(c,"")
            if isinstance(v,float): v=f"{v:.4g}"
            vals.append(str(v)[:60].replace("|","/"))
        lines.append("| "+" | ".join(vals)+" |")
    return "\n".join(lines)

ms_dr4=MS[MS.table=="dr4"] if len(MS) and "table" in MS else pd.DataFrame()
tot_gaia=int(ms_dr4.n_gaia.sum()) if len(ms_dr4) else 0
tot_match=int(ms_dr4.n_match1.sum()) if len(ms_dr4) else 0
tot_ctrl=int(ms_dr4.ctrl_max.max()) if len(ms_dr4) else 0
short_desc=f"DR4 x Roman 1020/1083: {tot_match} primary matches vs ctrl<={tot_ctrl}; {unk_n} unknown candidates survive all gates"
if len(short_desc)>120: short_desc=short_desc[:117]+"..."
claim=(f"Gaia DR4 (ESA TAP gaiadr4.gaia_source and vari tables, queried 2026-12-13 with must-return canaries passed) cross-matched to Roman "
       f"ecliptic-stare fields on disk: program 1020 (19 ucd master fields) and program 1083 (Orion mosaic master plus a frozen 12-exposure "
       f"subset sample for the 303-deg stare). Frozen rules were written 2026-12-13 before any Gaia cone (RULES.md in the tables bundle). "
       f"DR4 sources in the footprint boxes total {tot_gaia}; primary proper-motion-propagated matches to the Roman quality sample within "
       f"1 arcsec number {tot_match} (per-field real vs 60-arcsec shifted controls in the body). Category A (DR4-only, no DR3 counterpart at "
       f"source or Roman level) has {len(A)} matches; category C (PM>100 mas/yr, PM S/N>=5) has {len(C)}; category B (DR4 vari_summary, "
       f"0.3-arcsec match) has {len(B)} rows characterized with Roman epoch data, of which the Roman-suggestive subset is tabulated. "
       f"SSO/moving objects are excluded by tracklet propagation and Roman det-table motion/scatter cuts (sibling gaiadr4sso scope). "
       f"Headline unknown-object verdicts are in the first body table: {unk_n} object(s) pass every frozen gate (tier match, DR3/Skydex/SIMBAD "
       f"disposition, motion exclusion, pixel pass where triggered); all other shortlist objects are dispositioned known / artefact-suspect / "
       f"mover-suspect / unconfirmed / not-claimed with reasons. Classifications quoted are Gaia DR4's, inherited and stated as such. "
       f"No external report is made by this search.")
if unk_n==0:
    claim_type="null-result"
else:
    claim_type="measurement"

fig_main="fig_footprints_counts.png" if "fig_footprints_counts.png" in figs else (sorted(figs.keys())[0] if figs else "fig_footprints_counts.png")
repro_files=[]
for f in ["run_all.sh"]+code_files:
    if os.path.exists(f"{DRAFT}/code/{f}"):
        repro_files.append((f"findings/code/{ID}/{f}", "Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest"))
for _bn in ("tables_bundle1.txt","tables_bundle2.txt","tables_bundle3.txt"):
    repro_files.append((f"findings/assets/{ID}/{_bn}","Tables bundle part (RULES, stats, planted test, candidates, dispositioned shortlist, pixel results, footprint audit, TAP log tail, query-cache manifest; split at 300KB line boundaries)"))
for name in sorted(figs):
    repro_files.append((f"findings/assets/{ID}/{name}","Figure"))
repro_yml=chr(10).join([f"  - path: {p}\n    label: '{lab}'" for p,lab in repro_files])

summary_dim=f"total DR4 in boxes {tot_gaia}; shifted-60as control max per field in body table"
rows_yml=[]
def srow(label,value,dim):
    rows_yml.append(f"- label: '{label}'\n  value: '{value}'\n  dim: '{dim}'")
srow("DR4 primary matches (1 arcsec, PM-propagated)", f"{tot_match}", summary_dim)
srow("A: DR4-only Roman matches", f"{len(A)}", "no DR3 at source level (2020.0, 1as) and no DR3 at Roman level (1as)")
srow("C: high-PM DR4 (PM>100 mas/yr, S/N>=5)", f"{len(C)}", "Gaia-known by construction unless Skydex/SIMBAD say otherwise; dispositioned per object")
srow("B: DR4 vari 0.3-arcsec matches", f"{len(B)}", "Roman characterization in vari table; suggestive subset flagged")
srow("Unknown candidates passing all gates", f"{unk_n}", "see first body table; pixel/motion/SIMBAD/Skydex per object")
srow("Planted test", "PASS" if len(PL) and (PL.recovered_rid==PL.planted).all() else "see tables", "20 synthetic PM rows per field through the matching path")
srow("Cuts frozen", "2026-12-13", "before Gaia cones; amendments dated in RULES")

unk_cols=["category","field","gaia_source_id","roman_ra","roman_dec","phot_g","verdict"]
body=f"""# Gaia DR4 x Roman ecliptic stare (1020/1083): unknown-object verdicts first, then counts and controls

## UNKNOWN-OBJECTS verdict table (headline)

{md_table(unk, unk_cols, 40) if len(unk) else "No object passes every frozen gate as an unknown candidate. Every shortlist object is dispositioned below (known / artefact-suspect / mover-suspect / unconfirmed / not-claimed). The full dispositioned shortlist is in the tables bundle."}

Verdict counts over the dispositioned shortlist ({len(D)} objects, A/B/C triggers in RULES): {D.verdict.value_counts().to_dict() if len(D) else {}}.

Candidate-not-claimed rows (pixel not checked/failed or Roman-unconfirmed; not claimed): {len(notclaim)}.

## Counts and controls (real vs shifted, frozen gates)

{md_table(ms_dr4.assign(field=ms_dr4.field, n_gaia=ms_dr4.n_gaia, n_match1=ms_dr4.n_match1, ctrl_max=ms_dr4.ctrl_max) if len(ms_dr4) else ms_dr4, ["field","n_gaia","n_match1","n_match03","ctrl_max"], 30) if len(ms_dr4) else "(match_stats missing)"}

Planted test through the matching path: {PL.to_dict("records") if len(PL) else "not available"}.

## Category A — DR4-only sources matched to Roman (top by max(plx,PM) S/N)

{md_table(A, ["field","gaia_source_id","roman_rid","roman_ra","roman_dec","phot_g","pm_tot","plx_sn","rank_score","sep_arcsec"], 25) if len(A) else "(none)"}

## Category C — high-proper-motion DR4 stars with Roman counterparts

{md_table(C, ["field","gaia_source_id","roman_rid","roman_ra","roman_dec","phot_g","pm_tot","pm_sn","plx_sn","sep_arcsec"], 25) if len(C) else "(none)"}

## Category B — DR4 vari sources with Roman epoch characterization (top by DR4 trimmed range)

{md_table(B.sort_values("trimmed_range_g_fov",ascending=False) if len(B) and "trimmed_range_g_fov" in B else B, ["field","gaia_source_id","roman_rid","phot_g","trimmed_range_g_fov","period_days","period_source","classifier_class","roman_suggestive"], 25) if len(B) else "(none)"}

## Method in brief

Footprints, radii, gates and controls were frozen in RULES.md (2026-12-13) before Gaia cones, from on-disk Roman indices: 1020 ucd masters (19 fields), 1083 Orion irvar master, and 1083 303-deg stare polygon union with a frozen 12-exposure subset sample (no aggregated master exists on disk for that subfield; subset depth is stated as a limit). Gaia positions were propagated from each row ref_epoch to the Roman field epoch; primary radius 1 arcsec (vari tier 0.3 arcsec); shifted controls are +/-60 arcsec. Canaries (Sirius cone, 2-arcsec round-trip, Algol-field vari join, M13 canary id) passed before cones; every TAP attempt is logged and every tile cached (manifest in the bundle). Novelty gate before counting: muse_gaia4new/gaia4var/gaia4pm cover only 1049/1062/1084 on disk; muse_gaiadr4sso covers SSO linkage (different observable) — this search excludes moving objects by tracklet propagation plus Roman det-table motion/scatter cuts. Pixel stamps (L2 ranged reads) and the catalogue-level latent predecessor screen were run on the frozen triggers; SIMBAD fresh cones were canary-checked (Sirius) and Skydex match.py was run on the existing index (not rebuilt by this agent; index state is in the disposition log).

## What failed or was not checked

- TAP tile failures, if any, are listed per tile in the query log / manifest (failed tile = not checked for that tile, never treated as empty).
- SIMBAD failures are recorded per object as NOT CHECKED in the dispositioned shortlist; Skydex uses the existing on-disk index only.
- VSX/TNS direct checks: not checked (no on-disk list applied beyond Skydex/SIMBAD/DR3 as stated).
- 1083 303 subfield: Roman sample is the frozen 12-exposure subset (of 120); sources outside its linkage are not checked there.
- Orion motion test: catalogue linkage plus tracklet exclusion only (det-table motion fit not run for the mosaic; stated in RULES).
- Latent test is catalogue-level (predecessor catalogue detections on the same detector), not a pixel-level predecessor stamp, except where the stamp itself shows the source.
"""
claim_y=claim.replace("'", "''"); short_y=short_desc.replace("'", "''")
entry=f"""---
id: {ID}
name: 'Gaia DR4 x Roman ecliptic-stare fields 1020/1083: DR4-only, variable and high-PM sources matched to Roman'
batch_count: {len(D)}
short_description: '{short_y}'
claim: '{claim_y}'
claim_type: {claim_type}
status: candidate
kind: gaia-dr4-ecliptic-stare-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope WFI commissioning programs 1020 and 1083 (public products) and ESA Gaia DR4/DR3 TAP (public)'
  reported_to: not yet
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
{repro_yml}
  data_inputs: 'ESA Gaia DR4 gaiadr4.gaia_source and vari tables plus gaiadr3.gaia_source via TAP (generic client, cached cone/by-id CSVs rebuilt by 02_cones.py and 06_vari.py, manifest in tables_bundle1/2.txt); Roman public L4 catalogues via on-disk ucd/irvar masters and the frozen 1083-303 subset (03_build303.py), L2 stamps via ranged reads (pixlib.py)'
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/{ID}/{fig_main}
  figure_caption: 'Left: Roman 1020/1083 footprints with dispositioned shortlist positions. Right: DR4 primary matches per field vs the maximum 60-arcsec shifted control.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1020 (19 fields) and 1083 (Orion mosaic + 303-deg stare)
- Gaia DR4 gaia_source/vari tables and DR3 gaia_source via ESA TAP, queried 2026-12-13
summary_rows:
{chr(10).join(rows_yml)}
---

{body}
"""
# YAML single-quote safety: escape single quotes in claim/short_desc by doubling
entry=entry.replace("'", "'")  # frontmatter values above already quoted; claim contains apostrophes?
open(f"{DRAFT}/{ID}.md","w").write(entry)
logmsg(f"entry written short_desc_len={len(short_desc)} claim_len={len(claim)}")
print(f"ENTRY DONE unk={unk_n} short={len(short_desc)}")
