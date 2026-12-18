import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4m13spec"); SRC=os.path.join(ROOT,"skydex/muse_gaiadr4m13spec")
ID="roman-m13-gaia-dr4-spectroscopic-search"
D=os.path.join(SRC,ID); os.makedirs(D,exist_ok=True)
def loadj(n,d={}):
    p=os.path.join(W,n); return json.load(open(p)) if os.path.exists(p) else d
B=loadj("build_summary.json"); N=loadj("novelty_summary.json"); P=loadj("pixel_summary.json"); CAN=loadj("canary.json")
cat=pd.read_csv(os.path.join(W,"cone_catalogue.csv"),low_memory=False) if os.path.exists(os.path.join(W,"cone_catalogue.csv")) else pd.DataFrame()
try: claimed=pd.read_csv(os.path.join(W,"claimed_nonoverlap.csv"),low_memory=False)
except Exception: claimed=pd.DataFrame()
try: pix=pd.read_csv(os.path.join(W,"pixel_claimed.csv"),low_memory=False)
except Exception: pix=pd.DataFrame()
npix=int(pix.pixel_pass.fillna(False).sum()) if len(pix) and "pixel_pass" in pix else 0
# figure 1: sky map cone, coloured by cls; claimed stars
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
ax=axes[0]
for cls,col in [("QSO","tab:red"),("GALAXY","tab:blue"),("BOTH/AMBIG","tab:purple"),("STELLAR","tab:green"),("NONE","0.7")]:
    s=cat[cat.cls==cls] if len(cat) else cat
    if len(s): ax.scatter((s.ra-250.4218)*np.cos(np.radians(36.4599))*60,(s.dec-36.4599)*60,s=4,c=col,alpha=0.6,label=f"{cls} ({len(s)})")
if len(claimed): ax.scatter((claimed.ra-250.4218)*np.cos(np.radians(36.4599))*60,(claimed.dec-36.4599)*60,s=90,marker="*",edgecolor="k",c="gold",label="claimed non-overlap novelty")
ax.set_xlabel("arcmin from M13 centre (RA)"); ax.set_ylabel("arcmin (Dec)"); ax.legend(fontsize=7); ax.set_title("DR4 spec cone r<=0.75deg")
ax=axes[1]
labels=["novelty_pre\nreal","shiftRA60","shiftDec60","claimed\nnon-overlap","pixel\npass"]
vals=[B.get("novelty_pre_real",0),B.get("novelty_pre_shiftRA60",0),B.get("novelty_pre_shiftDec60",0),N.get("claimed_nonoverlap",0),npix]
ax.bar(labels,vals); ax.set_ylabel("entries"); ax.set_title("Frozen novelty funnel (real vs shifted)")
for i,v in enumerate(vals): ax.text(i,v+max(vals)*0.02+0.2,str(v),ha="center",fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(D,"fig_sky_funnel.png"),dpi=130); plt.close(fig)
# tables bundle
tab=[]
tab.append("### build_summary.json"); tab.append(json.dumps(B,indent=1,default=str))
tab.append("### novelty_summary.json"); tab.append(json.dumps(N,indent=1,default=str))
tab.append("### pixel_summary.json"); tab.append(json.dumps(P,indent=1,default=str))
tab.append("### canary.json"); tab.append(json.dumps(CAN,indent=1,default=str))
for n in ["planted_summary.txt","audit_log.txt"]:
    p=os.path.join(W,n); tab.append(f"### {n}"); tab.append(open(p).read() if os.path.exists(p) else "(missing)")
if len(claimed):
    cols=[c for c in ["source_id","ra","dec","cls","z","z_qsoc_prob","q_pQ","roman_sep_real","roman_sid","roman_det","roman_mag_f146","roman_nn","roman_r_arcmin","propagated"] if c in claimed.columns]
    tab.append("### claimed_nonoverlap.csv"); tab.append(claimed[cols].to_csv(index=False))
if len(pix): tab.append("### pixel_claimed.csv"); tab.append(pix.to_csv(index=False))
gal=cat[(cat.cls=="GALAXY")&np.isfinite(cat.z)&(cat.roman_sep_real<=1.0)] if len(cat) else cat
tab.append(f"### galaxy finite-z Roman<=1as catalogue cross-ids (n={len(gal)}, not claimed novel)")
if len(gal):
    cols=[c for c in ["source_id","ra","dec","z","roman_sep_real","roman_mag_f146","roman_r_arcmin"] if c in gal.columns]
    tab.append(gal[cols].to_csv(index=False))
for _n in ["simbad_claimed.csv"]:
    _p=os.path.join(W,_n); tab.append(f"### {_n}"); tab.append(open(_p).read() if os.path.exists(_p) else "(missing)")
tab.append("Full cone catalogue (all spec entries) is rebuilt by 02_build.py from the cached cone tables (provenance in build_summary.json); it is not staged (stage limits).")
open(os.path.join(D,"tables.txt"),"w").write("\n".join(tab))
prov=B.get("provenance",{}) if isinstance(B,dict) else {}
prov_txt="; ".join(f"{k}={v}" for k,v in prov.items()) if isinstance(prov,dict) else str(prov)
_cc=B.get("cls_counts",{}) if isinstance(B,dict) else {}
cls_txt="; ".join(f"{k} {v}" for k,v in _cc.items()) if isinstance(_cc,dict) else str(_cc)
def _clean(s): return str(s).replace("'","")
simbad_txt=_clean(N.get('SIMBAD_status','?')); ned_txt=_clean(N.get('NED_status','?'))
claim=(f"Catalogue cross-identification only; no new redshift is measured here. Gaia DR4 spectroscopic entries in the M13 cone "
 f"(r<=0.75deg at 250.4218,+36.4599; Roman program 1055 footprint) were matched at 1 arcsec to Roman date-1 sources. "
 f"Tables used with per-table provenance: {prov_txt}. Live ESA TAP canary at run time: {CAN.get('live_canary','not recorded')}; "
 f"cached qso/galaxy/ap_class cone tables from muse_m13apclass (canaries passed there 2026-12-13) are reused read-only while live TAP is down, and gum/grav_lens tables are NOT CHECKED if the canary failed. "
 f"Cone catalogue: {B.get('n_cone_catalogue','?')} entries ({cls_txt}); Roman counterpart <=1arcsec: {B.get('roman_match_le1as','?')} (1-2arcsec ring: {B.get('roman_match_1_2as','?')}). "
 f"Frozen spectroscopic-novelty criterion (finite redshift_qsoc with qsoc_prob>=0.5, quasar prob>=0.5, Roman F146 15-25 counterpart <=1arcsec, no Skydex <=5arcsec, no <2arcsec overlap with prior M13 lists): "
 f"pre-Skydex/pre-dedupe {B.get('novelty_pre_real','?')} real vs {B.get('novelty_pre_shiftRA60','?')} (+60arcsec RA) and {B.get('novelty_pre_shiftDec60','?')} (+60arcsec Dec shifted controls); claimed non-overlap {N.get('claimed_nonoverlap','?')}; pixel-pass {npix} of {P.get('n_pixel_attempted','?')} attempted (cap 5 brightest). "
 f"Galaxies with finite ugc redshift and a Roman counterpart are catalogue cross-ids only, not claimed novel. SIMBAD status: {simbad_txt}; NED status: {ned_txt}. "
 f"Frozen rules in the attached RULES.md were written 2026-12-14 before any M13 spec count by this agent (prior DSC-agent aggregates disclosed there).")
claimed_rows=""
if len(claimed):
    claimed_rows="\n".join(f"| {r.source_id} | {r.ra:.6f} | {r.dec:+.6f} | {r.z:.4f} | {r.roman_mag_f146:.2f} | {r.roman_sep_real:.2f} | {r.roman_sid} |" for _,r in claimed.iterrows())
else:
    claimed_rows="| (none) | | | | | | |"
pix_rows=""
pixpass_ids=set(pix[pix.pixel_pass==True].source_id.astype(str)) if len(pix) and "pixel_pass" in pix else set()
for _,r in (pix.iterrows() if len(pix) else []):
    pix_rows+=f"- {r.source_id}: status={r.get('status')} pixel_pass={r.get('pixel_pass')} centroid_off={r.get('centroid_off_pix')} peak_off={r.get('peak_off_pix')} growth_ratio={(r.get('growth',np.nan)/r.get('growth_comp_med',np.nan)) if np.isfinite(r.get('growth_comp_med',np.nan)) else 'n/a'} latent_frac={r.get('latent_frac')}\n"
entry=f"""---
id: {ID}
name: "Gaia DR4 spectroscopic (galaxy/QSO redshift) search in the M13 cone"
short_description: "DR4 qsoc/ugc spec entries in M13 cone vs Roman 1055: counts, controls, claimed cross-ids"
claim: '{claim}'
claim_type: measurement
status: candidate
kind: gaia-dr4-spec-m13
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope WFI program 1055 (M13); ESA Gaia DR4 TAP (gaiadr4.*) and read-only cached cone tables from muse_m13apclass"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman commissioning program 1055 + Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 (2026-12)
images:
  cutouts: []
  figure: findings/assets/{ID}/fig_sky_funnel.png
  figure_caption: "Left: DR4 spectroscopic cone catalogue (r<=0.75deg) by frozen class, gold stars = claimed non-overlap novelty entries. Right: frozen novelty funnel, real vs +60arcsec shifted controls, through pixel pass."
reproduce:
  command: "bash findings/code/{ID}/run_all.sh (run from the project root on kurn; steps load-gated wait>=40 never>=48, 1 worker, nice/ionice, single-threaded)"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline in order (00 audit, 01 canary, 02 build/match, 03 novelty/known, 04 pixel, 05 planted, 06 entry)"
    - path: findings/code/{ID}/tables.txt
      label: "Run summaries, canary, planted test, claimed table, pixel table, galaxy cross-ids"
    - path: findings/code/{ID}/RULES.md
      label: "Frozen rules (2026-12-14, before any M13 spec count by this agent)"
    - path: findings/code/{ID}/00_audit.py
      label: "Disk dedup audit (own folders, prior gaia4spec/m13xp/m13/m13apclass, cache provenance)"
    - path: findings/code/{ID}/01_canary.py
      label: "Own live ESA TAP canaries C1-C4; outage recorded as NOT CHECKED for live tables"
    - path: findings/code/{ID}/02_build.py
      label: "Cone catalogue from cached/live spec tables, gaia4spec verdicts, Roman matching, shifted controls"
    - path: findings/code/{ID}/03_novelty_known.py
      label: "Skydex 5arcsec screen, on-disk known-list dedupe <2arcsec, NED canary-gated cone attempt"
    - path: findings/code/{ID}/03b_simbad.py
      label: "SIMBAD Harvard TAP cones for claimed rows (sibling query form, field-row canary; Amendment A3)"
    - path: findings/code/{ID}/04_pixel.py
      label: "L2 pixel check of up to 5 brightest claimed entries (sibling calcut, read-only import)"
    - path: findings/code/{ID}/05_planted.py
      label: "Synthetic planted verdict/novelty cases through classify_lib"
    - path: findings/code/{ID}/06_figs_entry.py
      label: "This entry, figure and tables bundle builder"
    - path: findings/code/{ID}/classify_lib.py
      label: "Frozen gaia4spec verdict order and novelty criteria (1)(2)"
    - path: findings/code/{ID}/taplib.py
      label: "Sequential ESA TAP client rejecting HTML outage pages, generic UA, backoff"
  data_inputs: "Read-only: startable date1 parent (work/m13), cached DR4 cone tables (work/muse_m13apclass/raw, canaries there 2026-12-13), known lists (work/m13/ext), prior headline/finalist tables, Skydex index via match.py, L2 cal stamps via public bucket"
viewer: figure
---

## What this is

A Gaia DR4 spectroscopic-classification search in the M13 cone only (r<=0.75 deg at
250.4218,+36.4599; Roman program 1055 footprint), adapted from muse_gaia4spec
(deep fields) as frozen in the attached RULES.md on 2026-12-14 before any M13
specification match count by this agent. No new redshift is measured: every
redshift quoted is a DR4 catalogue value (redshift_qsoc for QSO entries,
redshift_ugc for galaxy entries) with table provenance in tables.txt.

Distinctness on disk (audit_log.txt in tables.txt): muse_gaia4spec covers
1049/1062/1084 only; muse_gaiadr4m13xp is AP-XP stellar parameters;
muse_gaiadr4m13 is PM membership/variables; muse_m13apclass is DSC
probability tiers (its 11 headline associations are deduped here at <2 arcsec,
never re-claimed). This search is the finite-redshift spectroscopic slice.

## Tables, outage handling, and controls

{json.dumps(prov,default=str)}

Live ESA TAP canary (own queries, sequential): {CAN.get('live_canary','not recorded')}.
The ESA archive outage precedent (HTTP 200 HTML maintenance page, also logged by
muse_gaiadr41043xp and muse_gaiadr4m13xp on 2026-12-14) is handled by rejecting
HTML bodies in taplib and recording live tables NOT CHECKED; the cached
qso_candidates/galaxy_candidates/ap_class cone tables fetched by muse_m13apclass
with passing canaries on 2026-12-13 are reused read-only where audit-verified.
gum_galaxy/gum_qso/grav_lens_redshift are NOT CHECKED unless the live canary
passed (see provenance above); a waiter reruns the live fetch unchanged when
ESA recovers. No empty live result is trusted.

Matching: nearest Roman date-1 source within 1.0 arcsec primary (1-2 arcsec ring
separate), Gaia PM propagation only where |PM|>10 mas/yr (flagged). Shifted
controls (+60 arcsec RA and Dec) give novelty-pre counts
{B.get('novelty_pre_shiftRA60','?')} and {B.get('novelty_pre_shiftDec60','?')} against
{B.get('novelty_pre_real','?')} real (pre-Skydex/pre-dedupe funnel, right panel of figure).

## Claimed spectroscopic cross-identifications (all claimed non-overlap rows)

| Gaia DR4 source_id | RA deg | Dec deg | redshift_qsoc | Roman F146 | sep arcsec | Roman sid |
|---|---|---|---|---|---|---|
{claimed_rows}

Pixel check (cap 5 brightest claimed, L2 stamps; PASS criteria in RULES.md):
{pix_rows if pix_rows else 'No pixel attempts (no claimed rows or import failure); see tables.txt.'}
Pixel-pass source_ids: {sorted(pixpass_ids) if pixpass_ids else 'none'}. Only pixel-pass
claimed rows are described as pixel-verified; all other rows are catalogue-level only.
Latent-image fractions are reported per row in tables.txt; the claim rests on the
multi-exposure date-1 parent catalogue, not a single pixel detection.

Known-object checks: Skydex 5 arcsec screen applied in the novelty funnel;
on-disk known_all/simbad_field/prior-list <2 arcsec overlaps excluded from claimed.
SIMBAD: {simbad_txt}. NED: {ned_txt}. Per-row results in tables.txt
scripts' outputs (work summaries staged in tables.txt).

## Counts

Cone catalogue {B.get('n_cone_catalogue','?')} entries; classes {cls_txt}.
Roman counterpart <=1 arcsec for {B.get('roman_match_le1as','?')} entries; 1-2 arcsec ring
{B.get('roman_match_1_2as','?')}. Galaxy entries with finite ugc redshift and a Roman
counterpart: {B.get('galaxy_finite_z_roman_le1','?')} catalogue cross-ids (not claimed novel).
Planted test: see tables.txt (planted_summary.txt).

## Not checked

Live gum_galaxy/gum_qso/grav_lens_redshift and any live cone refresh if the ESA
canary failed (NOT CHECKED, waiter armed); per-source XP spectra (not this search);
Roman spectra/redshifts (none measured); NED/SIMBAD where their canaries failed
(stated above, never a pass); pixel checks beyond the frozen cap of 5.
"""
open(os.path.join(D,f"{ID}.md"),"w").write(entry)
print("entry written",ID,"claimed",len(claimed),"pixpass",npix)
