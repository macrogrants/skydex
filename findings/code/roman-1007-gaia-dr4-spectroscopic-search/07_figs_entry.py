import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pandas as pd, numpy as np, matplotlib, shutil
matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT="work/muse_gaiadr41007spec"; SRC="skydex/muse_gaiadr41007spec"
os.makedirs(SRC+"/attach",exist_ok=True)
def rd(p,defv=""):
    try: return open(p).read()
    except Exception: return defv
def readcsv(p):
    try: return pd.read_csv(p,dtype={"source_id":str},low_memory=False)
    except Exception: return pd.DataFrame()
S=readcsv(OUT+"/spec_catalogue_novelty.csv")
waiter=len(S)==0
ID="roman-1007-gaia-dr4-spectroscopic-search" if not waiter else "roman-1007-gaia-dr4-spectroscopic-not-checked"
FIG="fig_1007spec.png"
if not waiter:
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    ax=axes[0]
    for cls,col in [("GALAXY","tab:blue"),("QSO","tab:red"),("AMBIG","tab:purple")]:
        d=S[S.dr4_class==cls]; ax.scatter(d.ra_prop,d.dec_prop,s=4,c=col,label=cls+" n="+str(len(d)),alpha=0.7)
    m=S[pd.to_numeric(S.sep_orph_real,errors="coerce")<=1.0]
    ax.scatter(m.ra_prop,m.dec_prop,s=22,facecolors="none",edgecolors="k",label="Roman orphan <=1as n="+str(len(m)))
    ax.set_xlabel("RA deg"); ax.set_ylabel("Dec deg"); ax.set_title("DR4 spec entries in 1007 box"); ax.legend(fontsize=7)
    ax2=axes[1]
    def cnt(mask): return int(mask.sum())
    so=pd.to_numeric(S.sep_orph_real,errors="coerce"); sr=pd.to_numeric(S.sep_rall_real,errors="coerce")
    sdo=pd.to_numeric(S.sep_orph_shdec,errors="coerce"); sdr=pd.to_numeric(S.sep_rall_shdec,errors="coerce")
    sro=pd.to_numeric(S.sep_orph_shra,errors="coerce"); srr=pd.to_numeric(S.sep_rall_shra,errors="coerce")
    nov=int((S.novelty_pass==True).sum()) if "novelty_pass" in S else 0
    real=[cnt(so<=1),cnt(sr<=1),cnt((so<=1)&(sr<=1)),nov]
    sh1=[cnt(sdo<=1),cnt(sdr<=1),cnt((sdo<=1)&(sdr<=1)),0]
    sh2=[cnt(sro<=1),cnt(srr<=1),cnt((sro<=1)&(srr<=1)),0]
    labels=["orphan\n<=1as","rall\n<=1as","both","novelty\nN1-N4"]
    x=np.arange(len(labels)); w=0.25
    ax2.bar(x-w,real,w,label="real"); ax2.bar(x,sh1,w,label="+60as Dec"); ax2.bar(x+w,sh2,w,label="+60as RA")
    ax2.set_xticks(x); ax2.set_xticklabels(labels,fontsize=8); ax2.set_ylabel("DR4 spec entries"); ax2.set_title("Real vs shifted Roman matches"); ax2.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(SRC+"/"+FIG,dpi=70); plt.close(fig)
else:
    fig,ax=plt.subplots(figsize=(8,3)); ax.axis("off")
    ax.text(0.5,0.5,"Gaia DR4 TAP NOT CHECKED\n(see entry; rerun when ESA/AIP TAP recovers)",ha="center",va="center",fontsize=13)
    fig.savefig(SRC+"/"+FIG,dpi=70); plt.close(fig)
b=[]
for name,path in [("RULES.md (frozen 2026-12-14)","work/muse_gaiadr41007spec/RULES.md"),("audit.txt","work/muse_gaiadr41007spec/audit.txt"),("inventory_log.txt (controls C1-C4, endpoint)","work/muse_gaiadr41007spec/raw/inventory_log.txt"),("fetch_log.txt","work/muse_gaiadr41007spec/raw/fetch_log.txt"),("match_summary.txt","work/muse_gaiadr41007spec/match_summary.txt"),("novelty_summary.txt","work/muse_gaiadr41007spec/novelty_summary.txt"),("pixel_summary.txt","work/muse_gaiadr41007spec/pixel_summary.txt"),("cones_log.txt (SIMBAD/NED canaries)","work/muse_gaiadr41007spec/cones_log.txt")]:
    b.append("### "+name+"\n"+rd(path,"(missing)"))
if not waiter:
    m=S[pd.to_numeric(S.sep_orph_real,errors="coerce")<=1.0].copy()
    cols=[c for c in ["source_id","ra_prop","dec_prop","dr4_class","tables","prob_galaxy","prob_quasar","z","z_lower","z_upper","zprob","sep_orph_real","orph_mag","orph_sharp","sep_rall_real","rall_filt","rall_mag","rall_isext","rall_n_1as","n1_qso","n2_roman","novelty_pass","skydex_minsep"] if c in S.columns]
    b.append("### Roman-matched spec rows (orphan <=1as; full catalogue rebuilt by run_all.sh, not bundled)\n"+m[cols].to_csv(index=False))
    b.append("### class counts in frozen box\n"+S.dr4_class.value_counts().to_string()+"\n### table presence counts\n"+S.tables.str.split(";").explode().value_counts().to_string())
for extra in ["work/muse_gaiadr41007spec/pixel_verdicts.csv","work/muse_gaiadr41007spec/cone_disposition.csv"]:
    if os.path.exists(extra): b.append("### "+extra+"\n"+rd(extra)[:20000])
open(SRC+"/attach/tables_bundle.txt","w").write("\n".join(b))
for f in ["taplib.py","00_audit.py","01_inventory.py","02_fetch.py","03_match.py","04_novelty.py","05_pixel.py","06_known.py","07_figs_entry.py","30_stage.py","run_all.sh"]:
    src="code/muse_gaiadr41007spec/"+f
    if os.path.exists(src): shutil.copy(src,SRC+"/attach/"+f)
shutil.copy("work/muse_gaiadr41007spec/RULES.md",SRC+"/attach/RULES.md")
msum=rd(OUT+"/match_summary.txt"); nsum=rd(OUT+"/novelty_summary.txt"); psum=rd(OUT+"/pixel_summary.txt"); ksum=rd(OUT+"/cones_log.txt")
if waiter:
    claim="NOT CHECKED waiter draft, explicitly not a null result. The frozen Gaia DR4 spectroscopic search of the program 1007 cone/box (RA 293.55-295.30, Dec 45.80-46.90) did not execute because both the ESA TAP endpoint and the AIP partner async TAP fallback failed their must-return canaries in the inventory step. No DR4 galaxy_candidates, qso_candidates, gum_galaxy or gum_qso row was fetched or trusted, so no spec count, Roman match count or novelty verdict exists. Rerun code/muse_gaiadr41007spec/run_all.sh unchanged when either TAP endpoint returns CSV with controls C1-C4 passing; caches make the rerun cheap. Frozen rules were written 2026-12-14 before any spec count or match."
    short="Gaia DR4 1007 spectroscopic search NOT CHECKED: TAP canaries failed; rerun in entry"
    batch=""
else:
    n=len(S); cls=(", ".join(str(int(c))+" "+str(k) for k,c in S.dr4_class.value_counts().sort_index().items()))
    nov=int((S.novelty_pass==True).sum()) if "novelty_pass" in S else 0
    claim=("Catalogue cross-identification only; no new redshift is measured here. Gaia DR4 spectroscopic tables (galaxy_candidates redshift_ugc, qso_candidates redshift_qsoc, gum_galaxy/gum_qso; supporting ap_class and grav_lens_redshift) in the frozen program 1007 box RA 293.55-295.30 Dec 45.80-46.90 were matched at 1 arcsec (2 arcsec ring separately) to existing Roman 1007 products (muse_1007orphan F146 cluster sample and muse_1007nss per-exposure catalogue). Spec catalogue n="+str(n)+" entries in box ("+cls+"). Real Roman matches within 1 arcsec are tabulated per class in the bundle against +60 arcsec Dec and RA shifted controls. Frozen novelty criterion N1-N4 is met by "+str(nov)+" entries before the capped pixel check; pixel and SIMBAD/NED outcomes are stated per object in the bundle, with NOT CHECKED wherever a canary or fetch failed. DR4 classes and redshifts are catalogue facts from the named tables under the RULES frozen 2026-12-14 before any spec count (method adapted from muse_gaia4spec for PFAC/COSMOS/EDFS).")
    short=("Gaia DR4 spectroscopy in Roman 1007 box: "+str(n)+" spec entries matched to Roman products; "+str(nov)+" novelty candidates")[:120]
    batch=("batch_count: "+str(nov)+"\n") if nov>=2 else ""
claim=claim.replace("'","")
figcap=("Gaia DR4 spectroscopic entries in the frozen 1007 box: left sky positions by DR4 class with Roman orphan matches circled; right real vs +60 arcsec shifted Roman-match counts." if not waiter else "NOT CHECKED: no DR4 spec rows were fetched (TAP canaries failed). This figure is a label only, not data.")
entry = """---
id: {ID}
name: "Gaia DR4 spectroscopic search in the Roman program 1007 cone/box"{waitersuffix}
short_description: "{short}"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: gaia-dr4-spectroscopic-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
{batch}coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope WFI commissioning program 1007 mosaic (2026-11-14/15; parent products muse_1007orphan and muse_1007nss); Gaia DR4 TAP gaiadr4.* read-only sequential queries (ESA sync first, AIP partner async fallback once if ESA unavailable)"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman commissioning program 1007 + Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 (2026-12)
images:
  cutouts: []
  figure: findings/assets/{ID}/{FIG}
  figure_caption: "{figcap}"
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline in order (load gate, 1 worker): audit, inventory/canaries, spec fetch, Roman match, novelty/Skydex, pixel, SIMBAD/NED, figs/entry, staging"
    - path: findings/code/{ID}/tables_bundle.txt
      label: "Audit, TAP/inventory/fetch logs with endpoint and canary outcomes, match/novelty/pixel/cone summaries, Roman-matched spec rows, pixel and SIMBAD/NED verdicts (full spec catalogue rebuilt by run_all.sh)"
    - path: findings/code/{ID}/RULES.md
      label: "Frozen rules dated 2026-12-14 before any spec count or match, incl. ESA/AIP outage rule and novelty criterion N1-N4"
    - path: findings/code/{ID}/taplib.py
      label: "Sequential TAP client: ESA sync first, one logged switch to AIP partner async TAP if ESA unavailable"
    - path: findings/code/{ID}/00_audit.py
      label: "On-disk dedup audit and Roman parent schema/Skydex program check"
    - path: findings/code/{ID}/01_inventory.py
      label: "TAP_SCHEMA inventory and must-return controls C1-C4 before any footprint query"
    - path: findings/code/{ID}/02_fetch.py
      label: "DR4 spec fetch: 6 tiles galaxy/qso candidates plus gum boxes in frozen 1007 box, cached"
    - path: findings/code/{ID}/03_match.py
      label: "PM-propagated 1arcsec matching to Roman orphan clusters and per-exposure catalogue, shifted controls, ap_class/grav_lens supporting fetch"
    - path: findings/code/{ID}/04_novelty.py
      label: "Frozen novelty criterion N1-N4 with Skydex match.py screen"
    - path: findings/code/{ID}/05_pixel.py
      label: "Capped (5) Roman L2 pixel check of brightest novelty candidates"
    - path: findings/code/{ID}/06_known.py
      label: "Canary-first SIMBAD/NED cones on pixel-pass or novelty objects; failures NOT CHECKED"
    - path: findings/code/{ID}/07_figs_entry.py
      label: "This entry, figure and tables bundle builder"
    - path: findings/code/{ID}/30_stage.py
      label: "Staging script with limits, file-name and leftover-path checks"
  data_inputs: "Read-only parents: work/muse_1007orphan/sample_1007.parquet and det_1007.parquet; work/muse_1007nss/roman_all.parquet; Gaia DR4 TAP sequential read-only (generic UA sky-gaiadr41007spec/1.0); Skydex index via code/skydex/match.py; Roman L2 public bucket stamps fetched per pixel target and deleted"
viewer: figure
---

## What this is

{waiterplain}A Gaia DR4 spectroscopic-classification search restricted to the program 1007 cone/box, adapting the muse_gaia4spec method (PFAC/COSMOS/EDFS) to this single field. No new redshift is measured: DR4 classes and redshifts are catalogue values (redshift_ugc, redshift_qsoc, gum redshifts) quoted with provenance, cross-checked against existing Roman 1007 products only. Rules were frozen 2026-12-14 before any DR4 spec count or match for 1007 (see RULES.md in the bundle; parent results seen by then are disclosed there). The sibling muse_gaiadr41007xp search (AP-XP stellar classification of gaia_source stars in the same field) is a different observable and is not re-claimed here.

## Frozen gates and controls

Match radius 1.0 arcsec primary (1-2 arcsec ring separate); Gaia positions propagated to Roman epoch 2026.87 only where |PM|>10 mas/yr (flagged). Controls: spec positions shifted +60 arcsec in Dec and in RA, matched identically; real vs shifted counts are in the figure and bundle. Novelty requires all of N1-N4 in RULES.md; GALAXY entries are catalogue cross-ids, not novelty claims, under the frozen template. Pixel check is capped at the 5 brightest novelty candidates (L2 stamps, deleted after; fetch failure is PIXEL_NOT_CHECKED). SIMBAD/NED are canary-first on pixel-pass objects (or novelty objects if none pass pixel), 30 arcsec query radius with <2 arcsec flagged; any failure is NOT CHECKED per row, never silently a pass. Skydex novelty screen is 5 arcsec on the current local index.

## Results

Match summary as logged:
{msum}
Novelty summary as logged:
{nsum}
Pixel summary as logged:
{psum}
SIMBAD/NED canary lines as logged:
{klines}
{waiterinst}Full per-object spec catalogue is rebuilt by run_all.sh (step 03) and is not bundled whole; the bundle contains every Roman-matched (orphan <=1 arcsec) row plus all summary logs.

## Limits and not checked

- Tables failing TAP on both endpoints are NOT CHECKED per table (inventory/fetch logs in bundle), never treated as absences; an empty cone is never reported without a passing canary.
- Per-source XP/RVS spectra are not in gaiadr4 TAP for this search (gaia4spec inventory precedent); not checked.
- Roman counterpart characterisation uses the two existing parent products named above; no new Roman catalogue was built. R-all rows are per-exposure detections, not clusters.
- Latent test: pixel targets rest on multi-exposure orphan clusters; any single-visit target is flagged latent NOT CHECKED in the bundle. No single-date source is claimed.
- SIMBAD/NED/Skydex outcomes are exactly as logged in the bundle, including NOT CHECKED rows with canary outcomes and query dates.
"""
kdisp=rd(OUT+"/cone_disposition.csv")
klines="\n".join(ksum.splitlines()[:6])+"\nPer-object SIMBAD/NED verdicts (cone_disposition.csv):\n"+kdisp
entry=entry.format(ID=ID,FIG=FIG,short=short,claim=claim,batch=batch,figcap=figcap,
    waitersuffix=" (NOT CHECKED waiter draft)" if waiter else "",
    waiterplain="WAITER DRAFT. " if waiter else "",
    msum=msum or "(see bundle)", nsum=nsum or "(see bundle)", psum=psum or "(no pixel targets; see bundle)",
    klines=klines or "(see bundle cones_log)",
    waiterinst=("WAITER INSTRUCTION: this is NOT CHECKED, not a null. When ESA TAP or the AIP partner TAP returns CSV and controls C1-C4 pass, rerun run_all.sh unchanged; cached Roman products are read-only parents.\n" if waiter else ""))
open(SRC+"/"+ID+".md","w").write(entry)
print("entry written",ID,"waiter",waiter,"spec_n",len(S))
