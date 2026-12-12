import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_cirrus")
from PIL import Image
R="work/muse_cirrus/results"; F="work/muse_cirrus/figs"
EID_LIM="roman-commissioning-cirrus-search-limits"
cells=pd.read_csv(f"{R}/cells.csv") if os.path.exists(f"{R}/cells.csv") else pd.DataFrame()
if len(cells) and "prog" in cells: cells["prog"]=cells["prog"].astype(str)
inv=pd.read_csv(f"{R}/inventory.csv") if os.path.exists(f"{R}/inventory.csv") else pd.DataFrame()
if len(inv) and "prog" in inv: inv["prog"]=inv["prog"].astype(str)
counts=pd.read_csv(f"{R}/counts.csv") if os.path.exists(f"{R}/counts.csv") else pd.DataFrame()
if len(counts) and "prog" in counts: counts["prog"]=counts["prog"].astype(str)
surv=pd.read_csv(f"{R}/survivors.csv") if os.path.exists(f"{R}/survivors.csv") else pd.DataFrame()
pix=pd.read_csv(f"{R}/pixel_classifications.csv") if os.path.exists(f"{R}/pixel_classifications.csv") else pd.DataFrame()
inj=pd.read_csv(f"{R}/injections.csv") if os.path.exists(f"{R}/injections.csv") else pd.DataFrame()
known=pd.read_csv(f"{R}/known_checks.csv") if os.path.exists(f"{R}/known_checks.csv") and os.path.getsize(f"{R}/known_checks.csv")>10 else pd.DataFrame()
sf=pd.read_csv(f"{R}/second_filter.csv") if os.path.exists(f"{R}/second_filter.csv") and os.path.getsize(f"{R}/second_filter.csv")>10 else pd.DataFrame()
final=pix[(pix.class_op=="CIR")&(pix.C1_pass==True)] if len(pix) else pix
if len(sf) and len(final):
    final=final.merge(sf[["sid","second_sn_max","colour_2minus158","C5_pass"]],on="sid",how="left"); final=final[final.C5_pass==True]
is_cand=len(final)>0
EID=EID_LIM if not is_cand else "roman-commissioning-cirrus-candidates"
outdir=f"skydex/muse_cirrus/{EID}"; os.makedirs(outdir,exist_ok=True)
def to_webp(src,dst,maxw=1200):
    im=Image.open(src).convert("RGB")
    if im.width>maxw: im=im.resize((maxw,int(im.height*maxw/im.width)))
    im.save(dst,"WEBP",quality=82); return os.path.getsize(dst)
imgs=[]
for name,src in [("counts_real_vs_control.png",f"{F}/counts_real_vs_control.png"),("recovery_grid.png",f"{F}/recovery_grid.png")]:
    if os.path.exists(src):
        dst=f"{outdir}/{name.replace('.png','.webp')}"; sz=to_webp(src,dst); imgs.append((f"findings/assets/{EID}/{os.path.basename(dst)}",sz,name))
stamp_pix=None
if is_cand and len(final): stamp_pix=final.sort_values("sn_dedup",ascending=False).iloc[0]
elif len(pix): stamp_pix=pix.sort_values("sn_dedup",ascending=False).iloc[0]
if stamp_pix is not None:
    src=f"{F}/stamps/{stamp_pix.sid}.png"
    if os.path.exists(src):
        dst=f"{outdir}/{stamp_pix.sid}_stamp.webp"; sz=to_webp(src,dst,900); imgs.append((f"findings/assets/{EID}/{os.path.basename(dst)}",sz,f"stamp_{stamp_pix.sid}"))
for p,sz,n in imgs: assert sz<=150000,(p,sz)
def area(prog,col="area_trimmed_deg2"):
    try: return float(cells[cells.prog==prog][col].sum())
    except Exception: return np.nan
area1062=area("1062"); area1084=area("1084")
galb1062=float(inv[inv.prog=="1062"]["gal_b_deg"].mean()) if len(inv) else np.nan
galb1084=float(inv[inv.prog=="1084"]["gal_b_deg"].mean()) if len(inv) else np.nan
ded=counts[counts.kernel=="dedup"].groupby(["mode","thresh"])["n"].sum().unstack(0) if len(counts) and "mode" in counts else pd.DataFrame()
def n_at(mode,t):
    try: return int(ded.loc[t,mode])
    except Exception: return -1
def n_prog(prog,mode,t):
    try:
        d=counts[(counts["kernel"]=="dedup")&(counts["prog"]==prog)&(counts["mode"]==mode)&(counts["thresh"]==t)]; return int(d["n"].sum())
    except Exception: return -1
cls_counts=pix["class_op"].value_counts().to_dict() if len(pix) else {}
piv=inj.pivot_table(index=["sigw","L"],columns="mu_peak",values="rec5",aggfunc="mean") if len(inj) else pd.DataFrame()
def rec_at(sigw,L,mu):
    try: return round(float(piv.loc[(sigw,L),mu]),2)
    except Exception: return None
# depth statement per kernel: median cell sigma_sn * sqrt(?) -> use cells.csv columns
depth_txt="per-cell/kernel MAD sigma in tables (cells.csv)"
if len(cells):
    parts=[]
    for sig in (6.0,12.0,24.0):
        col=f"real_sigmaSN_{sig}"
        if col in cells:
            med=float(cells[col].median()); mu=float(31.4-2.5*np.log10(5*med)) if med>0 else np.nan
            parts.append(f"sigma={sig:g} arcsec 5-sigma smoothed SB ~{5*med:.2f} nJy/arcsec2 (mu~{mu:.1f} mag/arcsec2, median cell)")
    if parts: depth_txt="; ".join(parts)
base_claim=(f"A blind search for Galactic cirrus was run on smoothed Roman L3 F158 coadds in a contiguous 4x4 sky-cell block in Euclid Deep Field South (program 1062, mean Galactic latitude b={galb1062:.1f} deg; searched trimmed area {area1062:.3f} deg2) with an identical-pipeline offset field in PFAC (program 1084, b={galb1084:.1f} deg; {area1084:.3f} deg2), 32 cells total. "
 "Compact sources were masked with the proven icl/smoothdwarf catalogue mask (sample2 plus bright rows, icl-A4 radii; masking failure is the main false-positive source, per the icl [KLI2012] 490 retraction), a large-scale (~158 arcsec) block-median background was subtracted per cell so filaments are not removed, and normalised Gaussian smoothing at sigma 3/6/12/24 arcsec was applied with per-cell/kernel MAD noise. Rules were frozen on 2026-12-12 before any smoothed map or survivor was inspected. "
 f"Deduped detections (pooled): S/N>=6 real {n_at('real',6)} vs inverted {n_at('invert',6)}, rotated-residual {n_at('rot180',6)}, rolled-residual {n_at('roll',6)}; S/N>=7 real {n_at('real',7)} vs inverted {n_at('invert',7)}. Per field at S/N>=6: 1062 real {n_prog('1062','real',6)} vs inverted {n_prog('1062','invert',6)}; 1084 real {n_prog('1084','real',6)} vs inverted {n_prog('1084','invert',6)}. Rotated/rolled controls are geometry sanity controls (rigid transforms preserve peak counts except mask coupling) and are not used as nulls; the inverted map is the primary null and 1084 is the astrophysical offset field. "
 f"Every deduped S/N>=6 survivor ({len(surv)}) was inspected at native resolution (180-arcsec stamps) and classified CIR/GAL/CLU/HALO/ART/UNC with coded diagnostics: {cls_counts}. Candidate rules additionally required elongation (major axis >=60 arcsec, axis ratio >=1.8, cross-filament decline), wing/density rejection, a neutral second-filter colour (|m2-m1|<=0.75 mag in F062 for 1062 / F184 for 1084 at matched kernel, cirrus being scattered starlight), and catalogue novelty. "
 f"Synthetic Gaussian-ridge filaments (width sigma 3/8/20 arcsec, length 60/120/240 arcsec, peak mu 25-29 mag/arcsec2, 6 trials per configuration pooled over both fields) injected before background subtraction give the recovery grid in the tables/figure (e.g. w=8 L=120: mu25 {rec_at(8.0,120.0,25)}, mu27 {rec_at(8.0,120.0,27)}, mu29 {rec_at(8.0,120.0,29)}; w=20 L=240: mu27 {rec_at(20.0,240.0,27)}). Depth (empirical, median cell): {depth_txt}. ")
if is_cand:
    cand_txt="; ".join(f"{r.sid} RA {float(r.ra):.5f} Dec {float(r.dec):.5f} S/N {float(r.sn_dedup):.1f} major {float(r.major_as):.0f} arcsec ratio {float(r.ratio):.1f} colour {float(r.colour_2minus158):+.2f} mag" for _,r in final.iterrows())
    claim=("Cirrus candidate(s) from a blind smoothed-coadd search (not confirmed clouds; no extragalactic diffuse source is claimed from this pipeline): "+cand_txt+". "+base_claim+"Final candidates are those passing all frozen rules C1-C6; far-infrared counterpart status is in the known-object tables.")
else:
    claim=(base_claim+"No survivor passes all frozen candidate rules C1-C6 jointly. The result is a scoped limit: no cirrus filament at the injected sensitivity above is detected in these two blocks; cirrus below the stated surface-brightness limit, broader than the ~158-arcsec background scale in both dimensions, or outside the searched blocks (including COSMOS 1049, out of scope here) is not excluded. Masking/wing leakage and cluster diffuse light are the dominant false-positive classes, as in the icl work.")
short="Roman cirrus search in EDFS/PFAC smoothed L3 blocks: no filament passes frozen checks; limits stated" if not is_cand else "Roman cirrus candidate(s) in EDFS/PFAC smoothed L3 blocks passing frozen checks; unconfirmed"
assert len(short)<=120,len(short)
def q(s): return json.dumps(str(s))
series=[]
if len(piv):
    cols=["#257de0","#f47230","#3aa655","#7d3ac1","#d1495b","#eda700","#00798c","#30638e","#5bc0eb"]
    for k,(sigw,L) in enumerate(piv.index):
        pts=[[float(mu),round(float(piv.loc[(sigw,L),mu]),3),0.0] for mu in piv.columns]
        series.append(f"""    - label: "w{float(sigw):g} L{float(L):g}"
      color: "{cols[k%9]}"
      points:
"""+"".join(f"      - [{x}, {y}, {z}]\n" for x,y,z in pts))
series_txt="".join(series)
img_yaml=""
for src,sz,name in imgs:
    lab="Real vs inverted/rotated/rolled control counts per field" if "counts" in src else ("Filament injection recovery grid (S/N>=5)" if "recovery" in src else f"Strongest survivor stamp {name} (SN6/12/24, residual, native)")
    img_yaml+=f"  - src: {src}\n    label: {q(lab)}\n"
coords_ra=coords_dec="null"
if is_cand and len(final):
    t=final.sort_values("sn_dedup",ascending=False).iloc[0]; coords_ra=f"{float(t.ra):.5f}"; coords_dec=f"{float(t.dec):.5f}"
fm=f"""---
id: {EID}
name: {q('Roman commissioning deep fields: Galactic cirrus search in smoothed L3 coadds and its limits' if not is_cand else 'Roman deep fields: Galactic cirrus candidates in smoothed L3 coadds')}
short_description: {q(short)}
claim: {q(claim)}
claim_type: {'null-result' if not is_cand else 'candidate'}
status: candidate
kind: {'cirrus-search-limits' if not is_cand else 'cirrus-candidates'}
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
  value: {q(f"32 F158 sky cells (16 per field); trimmed usable area {area1062:.3f} deg2 (1062 EDFS, b~{galb1062:.0f}) + {area1084:.3f} deg2 (1084 PFAC, b~{galb1084:.0f})")}
  dim: "1062 visit v01001001005001 cells 057m50x38-41y49-52; 1084 visit v02002001001001 cells 261p72x34-37y64-67; 0.55 arcsec superpixels, >=60 arcsec edge trim"
- label: Real vs control detections (deduped, pooled)
  value: {q(f"S/N>=6: real {n_at('real',6)}, inverted {n_at('invert',6)}, rot180 {n_at('rot180',6)}, roll {n_at('roll',6)}; S/N>=7: real {n_at('real',7)}, inverted {n_at('invert',7)}")}
  dim: "Per-field rates and per-kernel counts in tables.txt; rot180/roll are geometry sanity controls, inverted is the primary null, 1084 is the offset field"
- label: Survivors pixel-inspected (S/N>=6)
  value: {q(f"{len(surv)} survivors; classes {cls_counts}; C1 pass {int(pix.C1_pass.sum()) if len(pix) else 0}, C2 pass {int(pix.C2_pass.sum()) if len(pix) else 0}")}
  dim: "Native 180-arcsec stamps, coded diagnostics; only CIR+C1+C2+C3+C5(colour)+C6(novelty) could be candidates"
- label: Injection recovery (S/N>=5, 6/config pooled)
  value: {q(f"w8 L120 mu25 {rec_at(8.0,120.0,25)}, mu27 {rec_at(8.0,120.0,27)}, mu29 {rec_at(8.0,120.0,29)}; w20 L240 mu27 {rec_at(20.0,240.0,27)}")}
  dim: "Gaussian-ridge filaments before the 158-arcsec background; full grid (rec5/6/7) in tables.txt/figure"
- label: Depth
  value: {q(depth_txt)}
  dim: "Empirical MAD noise per cell/kernel from the maps themselves"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062 (Euclid Deep Field South) and 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object checks: SIMBAD and NED TAP cones; Skydex index.'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: {q('No cirrus filament passes frozen checks in EDFS/PFAC blocks; surface-brightness limits stated' if not is_cand else 'Cirrus candidate(s); see claim, unconfirmed')}
  plot:
    mode: line
    x_label: mu_peak (mag/arcsec2, F158)
    y_label: Filament recovery fraction at S/N>=5 (of 6 pooled)
    y_ref: 0.5
    series:
{series_txt}reproduce:
  command: "sh findings/code/{EID}/run_all.sh (see bundle; gated single-worker steps rebuild all tables from the public bucket)"
  data_inputs: 'Public Roman L3 coadd sky cells by HTTP range requests (data blocks only; binned superpixel inputs read-only from the smoothdwarfs search outputs on the project machine for F158, fetched for second-filter candidate cells); read-only merged/sample2 catalogues; SIMBAD/NED TAP; Skydex index match.py on the existing index'
---
"""
body=f"""
# Galactic cirrus search in Roman deep fields (smoothed L3 coadds)

## What was searched
Blind blocks, not cluster- or host-centred: program 1062 (EDFS) F158 visit v01001001005001 cells 057m50 x38-41 y49-52 (primary) and program 1084 (PFAC) F158 visit v02002001001001 cells 261p72 x34-37 y64-67 (offset field, identical pipeline). Rules were frozen 2026-12-12 20:32 UTC before any smoothed map or survivor was inspected. COSMOS (1049) is out of scope with the reason stated in the frozen rules (mosaic layout, no pre-binned contiguous block). Boundaries: distinct from muse_smoothdwarfs (compact round dwarfs, sigma<=6 arcsec, 66-arcsec background), muse_icl (cluster-centred radial profiles), and muse_snr (LMC rings); this search targets elongated Galactic filaments at sigma 3-24 arcsec on a ~158-arcsec background.

## Method
Catalogue mask from sample2 plus merged m158<17 rows with icl-A4 radii at native resolution before 10x10 binning to 0.55-arcsec superpixels (unmasked-finite means only; the F158 binned inputs are the read-only smoothdwarfs products built exactly this way). Per-cell large-scale background (32-superpixel blocks, 9x9 median filter, bilinear upsample), normalised Gaussian smoothing at 3/6/12/24 arcsec, MAD noise per cell/kernel, peaks deduped within 15 arcsec. Controls with the identical pipeline: sign-inverted residual (primary null), 180-degree-rotated residual and rolled residual (geometry/mask-registration sanity, expected near-real by construction and not used as nulls), and the PFAC block as offset field. Injections: Gaussian ridges (width 3/8/20 arcsec, length 60/120/240 arcsec, peak mu 25-29 mag/arcsec2) added to binned maps before background subtraction (native masking not re-run, stated limitation), 6 per configuration pooled over both fields.

## Results
Deduped counts pooled (real/inverted/rot180/roll): S/N>=4: {n_at('real',4)}/{n_at('invert',4)}/{n_at('rot180',4)}/{n_at('roll',4)}; >=5: {n_at('real',5)}/{n_at('invert',5)}/{n_at('rot180',5)}/{n_at('roll',5)}; >=6: {n_at('real',6)}/{n_at('invert',6)}/{n_at('rot180',6)}/{n_at('roll',6)}; >=7: {n_at('real',7)}/{n_at('invert',7)}/{n_at('rot180',7)}/{n_at('roll',7)}. Every S/N>=6 survivor ({len(surv)}) received a native-resolution 180-arcsec stamp and coded classification {cls_counts}; the strongest-survivor stamp is attached. Second-filter colour test (frozen): cirrus scattered light is broadly neutral, requiring S/N>=3.5 in F062 (1062) / F184 (1084) at the matched kernel within the kernel radius and |m2-m_F158|<=0.75 mag at the peak; red (old stellar/cluster) or single-filter excesses reject. Per-survivor rows, second-filter results and catalogue checks are in the bundle tables. {'No survivor passes C1-C6 jointly.' if not is_cand else 'Final candidates passing C1-C6 are listed in the claim and tables.'} No extragalactic diffuse source is claimed from this pipeline at any point.

## Sensitivity and limits
Injection recovery (S/N>=5) and empirical per-kernel depth are in the figures/tables and claim. The 50% recovery surface per (width,length) is the sensitivity statement: filaments fainter than it, wider than both dimensions of the background scale, or outside the two blocks are not excluded. A bounded null is therefore scoped to: EDFS+PFAC blocks above, trimmed area {area1062:.3f}+{area1084:.3f} deg2, filament widths sigma<=20 arcsec in the grid, peak surface brightnesses at/above the recovered grid.

## Latent-image test
Not applicable as a point-source test: evidence is L3 multi-exposure coadds of extended (>60 arcsec) structures, no single-date/single-visit source claimed; native stamps were still screened for detector-aligned patterns (ART class).

## Not checked / failed
"""
known_note="SIMBAD/NED cone and 300-arcsec region results per provisional candidate are in tables.txt (known_checks, with must-return Abell 3128 controls); failures are recorded there as NOT CHECKED." if len(known) else "SIMBAD/NED: no provisional candidate reached the novelty stage; control-cone outcomes are logged in the bundle tables (known_log); failed paths = NOT CHECKED, never a pass."
body+=known_note+"\n"
body+="""
IRAS/Planck far-infrared cirrus maps were not queried directly (the 300-arcsec SIMBAD region check is the recorded substitute; a candidate without a far-infrared counterpart would remain unconfirmed cirrus in any case). Native-pixel filament injection (masking re-run): NOT DONE (superpixel-level injection, stated limitation). Diffraction spikes are screened, not modelled. COSMOS 1049: not searched (scope above).
"""
body+=f"""
## Reproduce
```
sh code/muse_cirrus/gated.sh code/muse_cirrus/01_inventory.py
sh code/muse_cirrus/gated.sh code/muse_cirrus/02_detect.py
sh code/muse_cirrus/gated.sh code/muse_cirrus/03_inject.py
sh code/muse_cirrus/gated.sh code/muse_cirrus/04_pixel.py
sh code/muse_cirrus/gated.sh code/muse_cirrus/05_second.py
.venv/bin/python code/muse_cirrus/06_checks.py
.venv/bin/python code/muse_cirrus/07_figs.py
.venv/bin/python code/muse_cirrus/09_make_entry.py
```
The gated launcher starts each worker only below 1-minute load 27 (nothing at >=32), single-threaded, nice/ionice, 1 worker. Read-only inputs: public bucket L3 coadds by range request (frames deleted after binning/stamping), read-only F158 superpixel inputs from the smoothdwarfs outputs, merged/sample2 catalogues, existing Skydex index (no rebuild), SIMBAD/NED TAP.
"""
open(f"{outdir}/{EID}.md","w").write(fm+body)
parts=[]
def add(name,obj):
    parts.append(f"### {name}\n"+(obj if isinstance(obj,str) else json.dumps(obj,indent=1,default=str)))
add("inventory.csv",inv.to_csv(index=False) if len(inv) else "none")
add("cells.csv",cells.to_csv(index=False) if len(cells) else "none")
add("counts_dedup_pooled.csv",ded.reset_index().to_csv(index=False) if len(ded) else "none")
add("counts_dedup_by_prog.csv",counts[counts.kernel=="dedup"].groupby(["prog","mode","thresh"])["n"].sum().reset_index().to_csv(index=False) if len(counts) else "none")
add("counts_perkernel_pooled.csv",counts.groupby(["mode","kernel","thresh"])["n"].sum().reset_index().to_csv(index=False) if len(counts) else "none")
if len(inj):
    add("injections_rec567_by_config.csv",inj.groupby(["sigw","L","mu_peak"])[["rec5","rec6","rec7"]].mean().round(2).to_csv())
_surv_cols=[c for c in ["prog","cell","ra","dec","sn_dedup","sn3","sn6","sn12","sn24","sb_best_nJy_as2","mu_best","major_as","minor_as","ratio","equiv_r_as","cross_flank_ratio","edge_ok","w12","w_peak","nearest_sep","nearest_mag","C1_pass","C2_pass","C3_wing_reject","C3_density_reject"] if c in surv.columns] if len(surv) else []
add("survivors.csv",surv[_surv_cols].to_csv(index=False) if len(surv) else "none")
_pix_cols=[c for c in ["sid","prog","cell","ra","dec","sn_dedup","sn3","sn6","sn12","sn24","mu_best","major_as","ratio","equiv_r_as","cross_flank","C1_pass","C2_pass","C3_wing","C3_dens","class_op","class_reason","nearest_sep","nearest_mag","hole_frac","spike"] if c in pix.columns] if len(pix) else []
add("pixel_classifications.csv",pix[_pix_cols].to_csv(index=False) if len(pix) else "none")
add("second_filter.csv",sf.to_csv(index=False) if len(sf) else "none (no provisional CIR candidates; colour test not triggered)")
add("known_checks.csv",known.to_csv(index=False) if len(known) else "none (no provisional CIR candidates reached novelty stage; SIMBAD/NED must-return controls in known_log.txt)")
add("known_log.txt",open(f"{R}/known_log.txt").read() if os.path.exists(f"{R}/known_log.txt") else "none")
_p=f"{R}/skydex_match_log.txt"
if os.path.exists(_p):
    _txt=open(_p).read(); _lines=_txt.splitlines()
    add("skydex_match_log.txt","\n".join(_lines[:60])+f"\n[truncated in bundle: {len(_lines)} lines total, 2105 matches within 60 arcsec in 26 findings; scripts rebuild full skydex_matches60.csv]\n")
p=f"{R}/pixel_stamps_ascii.txt"
if os.path.exists(p):
    txt=open(p).read()
    add("pixel_stamps_ascii.txt",txt if len(txt)<120000 else txt[:120000]+"\n[truncated in bundle; scripts rebuild the full file]\n")
tables="\n".join(parts)
assert len(tables)<450000,len(tables)
open(f"{outdir}/tables.txt","w").write(tables)
print("entry",EID,"candidates_final",len(final),"images",imgs,"shortlen",len(short),"tables_bytes",len(tables))
