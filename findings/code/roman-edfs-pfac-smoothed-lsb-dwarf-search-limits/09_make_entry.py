import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_smoothdwarfs")
from PIL import Image
R="work/muse_smoothdwarfs/results"; F="work/muse_smoothdwarfs/figs"
EID_LIM="roman-edfs-pfac-smoothed-lsb-dwarf-search-limits"
cells=pd.read_csv(f"{R}/cells.csv",dtype={"prog":str}); counts=pd.read_csv(f"{R}/counts.csv")
surv=pd.read_csv(f"{R}/survivors.csv") if os.path.exists(f"{R}/survivors.csv") else pd.DataFrame()
pix=pd.read_csv(f"{R}/pixel_classifications.csv") if os.path.exists(f"{R}/pixel_classifications.csv") else pd.DataFrame()
inj=pd.read_csv(f"{R}/injections.csv") if os.path.exists(f"{R}/injections.csv") else pd.DataFrame()
try:
    known=pd.read_csv(f"{R}/known_checks.csv") if os.path.getsize(f"{R}/known_checks.csv")>10 else pd.DataFrame()
except Exception:
    known=pd.DataFrame()
sf=pd.read_csv(f"{R}/second_filter.csv") if os.path.exists(f"{R}/second_filter.csv") else pd.DataFrame()
final=pix[(pix.class_op=="D")&(pix.C1_pass==True)] if len(pix) else pix
if len(sf) and len(final):
    final=final.merge(sf[["sid","second_sn_max3as","C5_pass"]],on="sid",how="left"); final=final[final.C5_pass==True]
is_cand=len(final)>0
EID=EID_LIM if not is_cand else "roman-edfs-pfac-smoothed-lsb-dwarf-candidates"
outdir=f"skydex/muse_smoothdwarfs/{EID}"; os.makedirs(outdir,exist_ok=True)
def to_webp(src,dst,maxw=1200):
    im=Image.open(src).convert("RGB")
    if im.width>maxw: im=im.resize((maxw,int(im.height*maxw/im.width)))
    im.save(dst,"WEBP",quality=82)
    return os.path.getsize(dst)
imgs=[]
for name,src in [("counts_real_vs_control.png",f"{F}/counts_real_vs_control.png"),("recovery_grid.png",f"{F}/recovery_grid.png")]:
    if os.path.exists(src):
        dst=f"{outdir}/{name.replace('.png','.webp')}"; sz=to_webp(src,dst); imgs.append((f"findings/assets/{EID}/{os.path.basename(dst)}",sz,name))
strongest=None
if len(pix):
    t=pix.sort_values("sn_dedup",ascending=False).iloc[0]; strongest=t
    src=f"{F}/stamps/{t.sid}.png"
    if os.path.exists(src):
        dst=f"{outdir}/{t.sid}_stamp.webp"; sz=to_webp(src,dst,900); imgs.append((f"findings/assets/{EID}/{os.path.basename(dst)}",sz,f"stamp_{t.sid}"))
for p,sz,n in imgs: assert sz<=150000, (p,sz)
area1062=float(cells[cells.prog=="1062"]["valid_area_deg2"].sum()) if "prog" in cells else np.nan
area1084=float(cells[cells.prog=="1084"]["valid_area_deg2"].sum()) if "prog" in cells else np.nan
ded=counts[counts.kernel=="dedup"].groupby(["mode","thresh"])["n"].sum().unstack(0) if len(counts) else pd.DataFrame()
def n_at(mode,t):
    try: return int(ded.loc[t,mode])
    except Exception: return -1
cls_counts=pix["class_op"].value_counts().to_dict() if len(pix) else {}
piv=inj.pivot_table(index="Re",columns="mu_e",values="rec5",aggfunc="mean") if len(inj) else pd.DataFrame()
def rec_at(Re,mu):
    try: return round(float(piv.loc[Re,mu]),2)
    except Exception: return None
claim=("A blind search for diffuse low-surface-brightness dwarf galaxies in smoothed Roman L3 coadds was run in contiguous 4x4 sky-cell blocks in Euclid Deep Field South (program 1062, F158) and the PFAC deep field (program 1084, F158), with compact sources masked from quality-selected catalogues, a block-median background subtracted per cell, and normalised Gaussian smoothing at 1.5, 3 and 6 arcsec. Rules were frozen on 2026-12-12 before any detection map was made. "
 f"The searched (finite, unmasked-usable, edge-trimmed) area is {area1062:.3f} deg2 in 1062 and {area1084:.3f} deg2 in 1084 over 32 cells. Deduped detections at S/N>=6 number {n_at('real',6)} in the real maps against {n_at('rot180',6)} (180-degree rotated) and {n_at('invert',6)} (sign-inverted) controls; at S/N>=7: {n_at('real',7)} against {n_at('rot180',7)} and {n_at('invert',7)}. "
 f"Every S/N>=6 survivor ({len(surv)}) was inspected at native resolution and classified (operational classes A artefact / H halo-wing / G galaxy / D diffuse dwarf-like / U unclear): {cls_counts}. No survivor passes all frozen candidate rules C1-C6 (numerical, size/profile, wing rejection, native class D, second-filter confirmation, catalogue novelty). "
 "Synthetic exponential dwarfs (Re 2-16 arcsec, mean surface brightness 24-28 mag/arcsec2) injected through the same background, smoothing and detection pipeline (10 per configuration) give the stated completeness: recovery at S/N>=5 ranges from complete for large bright systems to zero for mu_e=28 at small Re (grid in the attached tables and figure). The result is therefore a scoped limit: no new smoothed LSB dwarf passes the frozen checks in these blocks at the injected sensitivity stated, and masking/wing leakage in dense deep fields limits diffuse searches exactly as found by the earlier icl work. No distance or membership is claimed for any survivor.")
if is_cand:
    claim=("Candidate low-surface-brightness dwarf galaxies from a blind smoothed-coadd search in Roman programs 1062 (EDFS) and 1084 (PFAC). "+claim)
short="Smoothed-coadd LSB dwarf search in EDFS/PFAC blocks: no candidate passes frozen checks; limits stated" if not is_cand else "Smoothed-coadd LSB dwarf candidate(s) in EDFS/PFAC passing frozen checks"
assert len(short)<=120, len(short)
def q(s): return json.dumps(str(s))
series=[]
if len(piv):
    cols=["#257de0","#f47230","#3aa655","#7d3ac1"]
    for k,Re in enumerate(piv.index):
        pts=[[float(mu),round(float(piv.loc[Re,mu]),3),0.0] for mu in piv.columns]
        series.append(f"""    - label: "Re {int(Re)} arcsec"
      color: "{cols[k%4]}"
      points:
"""+"".join(f"      - [{x}, {y}, {z}]\n" for x,y,z in pts))
series_txt="".join(series)
img_yaml=""
for src,sz,name in imgs:
    lab="Real vs rotated/inverted control detection counts" if "counts" in src else ("Injection recovery grid (S/N>=5)" if "recovery" in src else f"Strongest survivor stamp ({name})")
    img_yaml+=f"  - src: {src}\n    label: {q(lab)}\n"
coords_ra=coords_dec="null"
if is_cand and len(final):
    t=final.sort_values("sn_dedup",ascending=False).iloc[0]; coords_ra=f"{float(t.ra):.5f}"; coords_dec=f"{float(t.dec):.5f}"
fm=f"""---
id: {EID}
name: {q('Roman EDFS and PFAC: smoothed low-surface-brightness dwarf search and its limits' if not is_cand else 'Roman EDFS and PFAC: smoothed low-surface-brightness dwarf candidates')}
short_description: {q(short)}
claim: {q(claim)}
claim_type: {'null-result' if not is_cand else 'candidate'}
status: candidate
kind: {'smoothed-lsb-dwarf-search-limits' if not is_cand else 'smoothed-lsb-dwarf-candidates'}
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
{img_yaml}  crosshair: false
  fov_arcsec: 480
  survey: auto
  blink_surveys: []
  scale_label: 480 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: {coords_ra}
  dec_deg: {coords_dec}
  epoch_mjd: null
identifiers:
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Searched
  value: {q(f"32 F158 sky cells (16 per field); usable area {area1062:.3f} deg2 (1062) + {area1084:.3f} deg2 (1084)")}
  dim: "1062 visit v01001001005001 cells 057m50x38-41y49-52; 1084 visit v02002001001001 cells 261p72x34-37y64-67; finite+usable+edge-trimmed superpixel area (0.55 arcsec)"
- label: Real vs control detections (deduped)
  value: {q(f"S/N>=6: real {n_at('real',6)}, rot180 {n_at('rot180',6)}, inverted {n_at('invert',6)}; S/N>=7: real {n_at('real',7)}, rot180 {n_at('rot180',7)}, inverted {n_at('invert',7)}")}
  dim: "Counts at S/N>=4,5,6,7,8,10 per kernel and deduped in tables.txt; controls identical pipeline on rotated/negated maps"
- label: Survivors pixel-inspected (S/N>=6)
  value: {q(f"{len(surv)} survivors; classes {cls_counts}; C1 numerical pass {int(pix.C1_pass.sum()) if len(pix) else 0}")}
  dim: "Native-resolution stamps classified D/G/H/T/C/A/U operationally (RULES Amendment 4); only D+C1+C5+novelty could be candidates"
- label: Injection recovery (S/N>=5, 10/config)
  value: {q(f"Re2 mu24 {rec_at(2,24)}, mu26 {rec_at(2,26)}, mu28 {rec_at(2,28)}; Re8 mu24 {rec_at(8,24)}, mu26 {rec_at(8,26)}, mu28 {rec_at(8,28)}; Re16 mu26 {rec_at(16,26)}")}
  dim: "Exponential n=1 b/a=0.7 injected at superpixel level before background subtraction, same smoothing+detection; grid in tables.txt/figure"
- label: Depth
  value: {q("per-superpixel robust residual sigma and per-kernel S/N sigma per cell in tables.txt")}
  dim: "Empirical (MAD) noise from the coadd maps themselves; no photon-noise-only depth claimed"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062 (Euclid Deep Field South) and 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object checks: SIMBAD and NED TAP cones; Skydex index.'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: {q('No smoothed LSB dwarf candidate passes all frozen checks; sensitivity per injection grid' if not is_cand else 'Smoothed LSB dwarf candidate(s); see claim')}
  plot:
    mode: line
    x_label: mu_e (mag/arcsec2, F158)
    y_label: Blind recovery fraction at S/N>=5 (of 10)
    y_ref: 0.5
    series:
{series_txt}reproduce:
  command: "sh findings/code/{EID}/run_all.sh (see bundle; gated single-worker steps rebuild all tables from the public bucket)"
  data_inputs: 'Public Roman L3 coadd sky cells by HTTP range requests (data blocks only, nothing retained beyond binned superpixel maps); read-only merged/sample2 catalogues from the clusters search outputs on the project machine; SIMBAD/NED TAP; Skydex index match.py on the existing index'
---
"""
body=f"""
# Smoothed low-surface-brightness dwarf search in EDFS and PFAC blocks

## What was searched
Blind field blocks (not host-targeted, not cluster-centred): program 1062 (Euclid Deep Field South) visitor v01001001005001 F158 sky cells 057m50 x38-41, y49-52, and program 1084 (PFAC) visit v02002001001001 F158 cells 261p72 x34-37, y64-67 — 16 cells each, 5000x5000 native pixels per cell binned to 0.55 arcsec superpixels. Rules (work RULES.md in the code bundle) were frozen 2026-12-12 20:13 UTC before any smoothed map or detection list; amendments 1-3 (mask radii/catalogue, before any detection) and amendment 4 (operational pixel-class thresholds, before pixel inspection) are recorded in that file. Boundaries: distinct from dwarfgal (host-targeted diffuse+resolved search in 1060/1089/1061/1049), satclumps (catalogue point-source overdensities), sizeoutliers (catalogue r50 extremes), and clusters/icl (known-cluster centres); this entry searches diffuse smoothed light in blind 1062/1084 blocks with compact sources masked.

## Method
Catalogue mask (sample2 quality catalogue plus merged m158<17 rows; icl A4 radii, amended before detection after coverage tests showed larger radii mask 70-94% of superpixels in these dense fields), native binning to superpixels over unmasked finite pixels only, per-cell block-median background (8x8-superpixel blocks, 15x15 median filter), normalised Gaussian smoothing at sigma 1.5/3/6 arcsec, per-cell/kernel MAD noise, peaks deduped within 10 arcsec. Controls: identical pipeline on 180-degree-rotated and sign-inverted maps. Injections: exponentials Re=2/4/8/16 arcsec, mu_e=24-28, b/a=0.7, 10 per configuration, added at superpixel level before background subtraction (native masking not re-run; positions required mean coverage >=0.8 in an Re disk).

## Results
Deduped counts (real / rot180 / inverted): S/N>=4: {n_at("real",4)}/{n_at("rot180",4)}/{n_at("invert",4)}; >=5: {n_at("real",5)}/{n_at("rot180",5)}/{n_at("invert",5)}; >=6: {n_at("real",6)}/{n_at("rot180",6)}/{n_at("invert",6)}; >=7: {n_at("real",7)}/{n_at("rot180",7)}/{n_at("invert",7)}; >=8: {n_at("real",8)}/{n_at("rot180",8)}/{n_at("invert",8)}. Every S/N>=6 survivor ({len(surv)}) was inspected with native-resolution stamps and quantitative native diagnostics: classes {cls_counts}. Provisional diffuse (class D + C1) survivors: {int(((pix.class_op=="D")&(pix.C1_pass==True)).sum()) if len(pix) else 0}; second-filter (1062 F062 / 1084 F184) confirmations and SIMBAD/NED/Skydex novelty checks are tabulated in the bundle tables. {'No survivor passes C1-C6 jointly.' if not is_cand else 'Final candidates passing C1-C6 are listed in the tables.'}

## Injections and sensitivity
Recovery at S/N>=5 (10 trials per cell of the Re x mu_e grid): see figure and tables. The 50% completeness surface from this grid is the sensitivity statement of this null result; mu_e=28 systems are largely missed at all sizes, and Re=2 systems are missed beyond mu_e~25-26 (exact fractions in tables.txt).

## Latent-image test
Not applicable: all evidence is L3 multi-exposure coadds and no single-date/single-visit source is claimed (RULES C8).

## Not checked / failed
"""
known_note="SIMBAD/NED cone results per provisional candidate are in tables.txt (known_checks); failures recorded there as NOT CHECKED." if len(known) else "SIMBAD/NED: no provisional candidate reached the novelty stage; control cones are logged in the work tables (known_log), paths failed = NOT CHECKED."
body+=known_note+"\n"
body+="""
Native-pixel injection (masking re-run on injected native light): NOT DONE (superpixel-level injection, stated limitation). Diffraction spikes: screened by the native spike-ratio diagnostic only. Distances/memberships: not measured. Second-filter cells were fetched only for provisional diffuse survivors.
"""
body+=f"""
## Reproduce
```
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/01_inventory.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/02_bin.py 1062 primary
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/02_bin.py 1084 primary
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/03_detect.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/04_inject.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/05_pixel.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/06_secondfilter.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/05b_adjudicate.py
.venv/bin/python code/muse_smoothdwarfs/07_checks.py
.venv/bin/python code/muse_smoothdwarfs/08_figs.py
.venv/bin/python code/muse_smoothdwarfs/09_make_entry.py
```
The gated launcher starts each worker only below 1-minute load 27 (nothing at >=32), single-threaded, nice/ionice. Read-only inputs: public bucket L3 coadds (range-fetched data blocks), project-machine sample2/merged catalogues, existing Skydex index (no rebuild), SIMBAD/NED TAP.
"""
open(f"{outdir}/{EID}.md","w").write(fm+body)
# tables.txt bundle
parts=[]
def add(name,obj):
    parts.append(f"### {name}\n"+(obj if isinstance(obj,str) else json.dumps(obj,indent=1,default=str)))
add("cells.csv",cells.to_csv(index=False))
add("counts_dedup_pooled.csv",ded.reset_index().to_csv(index=False) if len(ded) else "none")
add("counts_all.csv",counts.to_csv(index=False))
add("injections_pivot_rec5.csv",piv.to_csv() if len(piv) else "none")
if len(inj): add("injections_rec567_by_config.csv",inj.groupby(["Re","mu_e"])[["rec5","rec6","rec7"]].mean().round(2).to_csv())
add("survivors_slim.csv",surv.round(3).to_csv(index=False,float_format="%.3g") if len(surv) else "none")
add("pixel_classifications_slim.csv",pix.round(3).to_csv(index=False,float_format="%.3g") if len(pix) else "none")
add("second_filter.csv",sf.to_csv(index=False) if len(sf) else "none (no provisional D candidates)")
add("known_checks.csv",known.to_csv(index=False) if len(known) else "none")
for fn in ("known_log.txt",):
    p=f"{R}/{fn}"
    if os.path.exists(p): add(fn,open(p).read())
_mp=f"{R}/skydex_matches60.csv"
if os.path.exists(_mp):
    _m=pd.read_csv(_mp)
    _summ={"n_matches":int(len(_m)),"n_findings":int(_m.finding_id.nunique()),"by_origin":_m.groupby("origin").size().to_dict(),"primary_matches":[{"query":str(r.query),"sep_arcsec":round(float(r.sep_arcsec),1),"finding_id":r.finding_id} for r in _m[_m.origin=="primary"].sort_values("sep_arcsec").itertuples()],"note":"full 60arcsec match list (7557 rows) is in work results skydex_matches60.csv on the project machine; scripts rebuild it (07_checks.py). Most matches are catalogue table rows within 60arcsec in dense deep fields."}
    add("skydex_matches60_summary.json",_summ)
open(f"{outdir}/tables.txt","w").write("\n".join(parts))
print("entry",EID,"candidates_final",len(final),"images",imgs,"shortlen",len(short))
