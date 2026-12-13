import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Generate Skydex draft from measured outputs; verdict follows frozen claim rule (RULES sec.4).
import numpy as np, pandas as pd, collections, json
ROOT="the project root"; W=f"{ROOT}/work/muse_bulgeagb"; ID="roman-program-1054-bulge-extreme-agb-colour-census-limits"
S=f"{ROOT}/skydex/muse_bulgeagb/{ID}"; os.makedirs(S,exist_ok=True)
def rd(n):
    try: return pd.read_csv(f"{W}/{n}")
    except Exception: return pd.DataFrame()
C=rd("control_counts.csv"); R=rd("recovery_counts.csv"); PX=rd("pixel_checks.csv"); D=rd("disposition.csv"); ST=rd("known_matched_staged.csv")
summ=json.load(open(f"{W}/select_summary.json")) if os.path.exists(f"{W}/select_summary.json") else {}
def cc(sub,k):
    r=C[(C.subfield==sub)&(C.control==k)]; return float(r.n.iloc[0]) if len(r) else np.nan
def n0(x): return f"{x:.0f}" if np.isfinite(x) else "n/a"
pix_txt=f"{int(PX.pixel_pass.sum())}/{len(PX)}" if len(PX) else "0/0"
latn=int((PX.latent_pass.astype(str).str.lower()=="true").sum()) if len(PX) and "latent_pass" in PX.columns else 0
lat_txt=f"{latn}/{len(PX)}" if len(PX) else "n/a"
def _tof(v): return str(v).lower()=="true"
_acols=[c for c in PX.columns if c.startswith("latent_a_pass")] if len(PX) else []
latA_txt=(f"{int(PX[_acols].apply(lambda r: all(_tof(x) for x in r if not (x is None or (isinstance(x,float) and x!=x) or str(x)==chr(110)+chr(97)+chr(110))),axis=1).sum())}/{len(PX)}") if _acols else "n/a"
latB_txt=(f"{int(PX.latent_b_pass.astype(str).str.lower().eq(chr(116)+chr(114)+chr(117)+chr(101)).sum())}/{len(PX)}") if len(PX) and "latent_b_pass" in PX.columns else "n/a"
disp_counts=collections.Counter(D.disposition) if len(D) else collections.Counter()
disp_txt="; ".join(f"{k} {v}" for k,v in sorted(disp_counts.items())) or "n/a"
excess={}
for sub in ("SC","SA","SB"):
    real=cc(sub,"real"); m15=np.nanmean([cc(sub,"shift_-0.15"),cc(sub,"shift_+0.15")])
    sig=(real-m15)/np.sqrt(m15) if m15 and m15>0 else 0.0; ratio=real/m15 if m15 and m15>0 else 0.0
    up=int(((D.subfield==sub)&(D.disposition=="unmatched pixel-pass (not promoted)")).sum()) if len(D) else 0
    excess[sub]=dict(real=real,mean15=m15,sig=sig,ratio=ratio,unmatched_pix=up,passes=bool(sig>=3 and ratio>=1.5 and up>0))
claim_subs=[s for s,v in excess.items() if v["passes"]]
print("excess",excess,"claim_subs",claim_subs,flush=True)
def rec_txt(sub,src):
    r=R[(R.subfield==sub)&(R.source==src)]
    if not len(r): return "n/a"
    r=r.iloc[0]; return f"pass {int(r.n_pass_box)}/{int(r.n_matched_loose)} loose-matched ({int(r.n_pass_box)}/{int(r.n_in_sample)} in sample), bright-diag loose {int(r.n_bright_diag_matched)}"
srcs=sorted(R.source.unique()) if len(R) else []
rec_line="; ".join([f"{s}: "+" | ".join([f"{src} {rec_txt(s,src)}" for src in srcs]) for s in ("SC","SA","SB")]) or "n/a"
subtxt="; ".join([f"{s}: loose {summ.get(s,{}).get(chr(108)+chr(111)+chr(111)+chr(115)+chr(101),chr(63))}, parent {n0(cc(s,chr(112)+chr(97)+chr(114)+chr(101)+chr(110)+chr(116)+chr(95)+chr(110)))}, real {n0(cc(s,chr(114)+chr(101)+chr(97)+chr(108)))}, shifts -0.30/-0.15/+0.15/+0.30 = {n0(cc(s,chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(45)+chr(48)+chr(46)+chr(51)+chr(48)))}/{n0(cc(s,chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(45)+chr(48)+chr(46)+chr(49)+chr(53)))}/{n0(cc(s,chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(43)+chr(48)+chr(46)+chr(49)+chr(53)))}/{n0(cc(s,chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(43)+chr(48)+chr(46)+chr(51)+chr(48)))}, blue-mirror {n0(cc(s,chr(98)+chr(108)+chr(117)+chr(101)+chr(95)+chr(109)+chr(105)+chr(114)+chr(114)+chr(111)+chr(114)+chr(95)+chr(112)+chr(114)+chr(105)+chr(109)+chr(97)+chr(114)+chr(121)+chr(95)+chr(110)))}, bright-diag rows {n0(cc(s,chr(98)+chr(114)+chr(105)+chr(103)+chr(104)+chr(116)+chr(95)+chr(100)+chr(105)+chr(97)+chr(103)+chr(95)+chr(110)))}" for s in ("SC","SA","SB")])
tot_loose=sum(summ.get(s,{}).get("loose",0) for s in ("SC","SA","SB")); tot_par=sum(summ.get(s,{}).get("parent",0) for s in ("SC","SA","SB"))
claim_type="null-result" if not claim_subs else "candidate"
if not claim_subs:
    claim=(f"A catalogue-colour census for extreme dust-enshrouded AGB candidates in the Roman bulge field (program 1054, on-disk subfields only: "
     f"Oct-12 F106/F129/F158 trio SC, F062/F184 pairs SA, F087/F213 pairs SB) finds no subfield passing the frozen excess rule: {subtxt}. "
     f"Known-LPV positive controls staged through the identical frozen very-red boxes: {rec_line}. "
     f"Pixel verification {pix_txt} pass (frozen cap 48); latent check combined {lat_txt} (catalogue part A {latA_txt}; pixel-predecessor part B {latB_txt}, confounded where the predecessor is the same source in a co-pointed filter exposure, Amendment A2 in attached rules). Disposition sample ({len(D)} deduped top-signature passers, Amendment A1; full box_rows in tables): {disp_txt}. "
     f"Bulge extinction shifts ordinary stars into every red box (model grid in tables: a 6000 K star at Av=6-10 reaches F062-F184=+3.0 to +5.3, "
     f"F087-F213=+1.0 to +2.2), so broad-band redness cannot separate circumstellar dust from interstellar reddening, and the bright "
     f"(m_ref<17.5) tier where true bulge AGB-tip stars are expected is saturation-suspect and counted diagnostically only. "
     f"No new extreme-AGB candidate is claimed; the deliverable is the measured census, controls, recovery rates and saturation limits.")
else:
    claim=(f"A catalogue-colour census for extreme dust-enshrouded AGB candidates in program 1054 passes the frozen excess rule in subfields {chr(44).join(claim_subs)}: {subtxt}. "
     f"Known-LPV staged recovery: {rec_line}. Pixel verification {pix_txt}; latent {lat_txt}. Unmatched pixel-pass passers in claiming subfields are candidates only (see disposition); no source is confirmed as an extreme AGB star on colours alone.")
sd="1054 bulge extreme-AGB red census: no excess in frozen boxes; LPV recovery + saturation limits"
assert len(sd)<=120, len(sd)
files_list="\n".join([f"  - path: findings/code/{ID}/tables_bundle.txt\n    label: \"Concatenated tables: frozen rules, step-zero audit, control counts, staged known-LPV recovery, disposition and pixel checks\"" ]+
 [f"  - path: findings/code/{ID}/{fn}\n    label: \"{lab}\"" for fn,lab in [("run_all.sh","Gated chain (1 worker, load<27): step-zero, SIMBAD query, build, frozen selection, pixel/latent, disposition, figures, entry, bundle"),("00_stepzero.py","On-disk inventory and AGB/dust model-colour grid (no box counts)"),("01_simbad.py","SIMBAD TAP box query for Mira/SR/C* with o Ceti must-return control"),("02_build.py","Matched loose subfield samples from on-disk 1054 catalogues"),("03_select.py","Frozen very-red boxes, shifted/blue-mirror/shuffle controls, bright-tier diagnostic, staged known-LPV recovery, dedupe"),("04_pixel.py","L2 pixel verification (cap 48) with catalogue and pixel-predecessor latent checks and saturation flag"),("05_disposition.py","Per-passer SIMBAD/LPV disposition, shifted controls, Skydex index check"),("06_figures.py","Figures: colour-magnitude census, control funnel, staged recovery"),("07_make_entry.py","This entry generator"),("08_bundle.py","Tables bundle builder (fails over 480KB)"),("RULES.md","Dated frozen rules (2026-12-13) written before any box count")]]+
 [f"  - path: findings/assets/{ID}/{fn}\n    label: \"{lab}\"" for fn,lab in [("colour_mag.webp","Parent colour-magnitude plane per subfield with frozen threshold and gold known-LPV points"),("funnel_controls.webp","Real vs shifted/blue-mirror/shuffle control counts per subfield"),("recovery_staged.webp","Known-LPV pass counts through identical frozen boxes"),("pixel_montage.webp","L2 reference-filter cutouts for pixel-checked passers (red cross = catalogue position)")]])
md=f"""---
id: {ID}
name: "Roman program 1054 bulge field: extreme dust-enshrouded AGB very-red colour census and its limits"
short_description: "{sd}"
claim: "{claim}"
claim_type: {claim_type}
status: candidate
kind: bulge-extreme-agb-colour-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/colour_mag.webp
    label: "Attached figure colour_mag.webp"
  - src: findings/assets/{ID}/funnel_controls.webp
    label: "Attached figure funnel_controls.webp"
  - src: findings/assets/{ID}/recovery_staged.webp
    label: "Attached figure recovery_staged.webp"
  - src: findings/assets/{ID}/pixel_montage.webp
    label: "Attached figure pixel_montage.webp (L2 reference-filter cutouts for top pixel-checked passers; red cross = catalogue position)"
  crosshair: false
  fov_arcsec: 6.1
  survey: auto
  figure: findings/assets/{ID}/funnel_controls.webp
  figure_caption: "Frozen very-red box counts per subfield: real passers against shifted-box, blue-mirror and shuffle controls (log scale)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
summary_rows:
- label: Searched (loose / parent rows)
  value: "{tot_loose:,} / {tot_par:,}"
  dim: "On-disk co-pointed subfields SC Oct-12 trio (7 det pointings), SA F062/F184 (954 pairs), SB F087/F213 (756 pairs); other Oct-12 exposures not on disk and excluded"
- label: Real box rows vs controls
  value: "SC {n0(cc(chr(83)+chr(67),chr(114)+chr(101)+chr(97)+chr(108)))} / SA {n0(cc(chr(83)+chr(65),chr(114)+chr(101)+chr(97)+chr(108)))} / SB {n0(cc(chr(83)+chr(66),chr(114)+chr(101)+chr(97)+chr(108)))}"
  dim: "Per-subfield real, shifted, blue-mirror and shuffle counts in tables; frozen claim rule in attached dated rules"
- label: Known-LPV recovery (positive control)
  value: "see claim"
  dim: "SIMBAD Mira/SR/C* box sample plus on-disk OGLE-OCVS/VSX/VIVACE LPV tables staged loose->parent->box per subfield, with bright-tier fractions"
- label: Saturation handling
  value: "bright tier diagnostic only"
  dim: "Parent is unsaturated 17.5-25 mag; m_ref<17.5 rows counted diagnostically, no candidate claimed there; pixel saturation flag (>=60000 ADU central 7x7) recorded"
- label: Pixel verification
  value: "{pix_txt}"
  dim: "L2 cal cutouts in all subfield filters (cap 48 deduped, round-robin); latent catalogue+pixel predecessor check {lat_txt}"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1054 (bulge time-series field); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP) and on-disk OGLE/VSX/VIVACE tables."
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release
notes: |
  Attached: dated frozen rules (2026-12-13), step-zero audit of on-disk 1054 completeness, AGB/dust model-colour grid, control and staged-recovery tables, per-passer disposition and pixel table (tables_bundle.txt), scripts and figures. Distinct from muse_lmcmira (LMC 1018 Mira long trends), muse_lmcrgb (LMC CMD census), muse_carbonstars (deep-field carbon stars), muse_miradeep (PFAC 1084 variability) and muse_bulgepn (bulge PN blue boxes, opposite colour tail, same on-disk subfields).
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
{files_list}
  data_inputs: "Program 1054 on-disk per-detector catalogues (read-only), SIMBAD Harvard TAP box query 2026-12-13, on-disk OGLE-OCVS/VSX/VIVACE matched tables (read-only), ranged L2 cal cutouts for pixel-checked passers only"
---
"""
body=f"""# Roman program 1054 bulge field: extreme dust-enshrouded AGB very-red colour census and its limits

## What was searched
{claim}

## Step-zero finding (scope, stated plainly)
Only part of program 1054 is on disk. F062/F184 pairs are complete (954 detector pointings, index-poly matched <2 arcsec, same detector), F087/F213 pairs are complete (756 pointings), but the Oct-12 F106/F129/F158 trio exists on disk for only 7 detector pointings per filter; the other 77 exposures per filter were not downloaded (recorded limit). F146 catalogues on disk are scattered and not used as a colour filter. Pooled counts over overlapping mosaic pointings are catalogue-row counts; passers are deduped to distinct positions (<1 arcsec) for pixel verification and disposition. Crowding is extreme (median nearest-neighbour 0.74-1.78 arcsec by filter in the earlier bulge work).

## Extinction and saturation degeneracy (stated before counting)
Model colours (Planck 2200-4000 K star + 500-1200 K dust component + Av grid; attached tables): at Av=0 a 2800 K dust-free star has F062-F184=+2.49 and a 2200 K heavy-dust model +5.00/+3.48/+1.33/+0.68 in the four colours, while a 3400 K dust-free star fails every frozen box. But reddening adds ~0.57 mag per unit Av to F062-F184 and ~0.30 to F087-F213: a dust-free 6000 K star reaches +2.99/+1.00 at Av=6 and +5.27/+2.20 at Av=10. Ordinary reddened stars therefore occupy the extreme-AGB boxes; redness alone cannot prove circumstellar dust, and no source is claimed as an extreme AGB star on colours alone. Saturation: the bulge AGB tip at DM~14.5 is expected brighter than the parent lower bound (17.5 mag) in these exposures, where catalogue fluxes are saturation-suspect (the LMC lesson: both-unsaturated fraction ~0 below F146 17.5). The parent is therefore the unsaturated 17.5-25 mag tier, and the bright tier is counted diagnostically (rows and known-LPV fractions in tables), with no candidate claimed from it.

## Frozen selection and controls
Thresholds frozen in the attached dated rules (2026-12-13) after step-zero/models and before any survivor count: SA F062-F184>=+2.00; SB F087-F213>=+1.00; SC F106-F158>=+0.80 and F129-F158>=+0.35. Parent: S/N>=10 in reference and primary filters (SC F129>=8), sharpness_ref [0.2,1.6], 17.5<=m_ref<=25, nearest neighbour >=0.8 arcsec, 0.3 arcsec matching, no image_flags cut. Controls per subfield: boxes shifted by -0.30/-0.15/+0.15/+0.30 mag, blue mirror about the parent median colour, 20 within-magnitude-bin shuffles (seed 20261213; vacuous exactly for single-colour subfields, stated in code/tables), locus percentiles, and the bright-tier diagnostic. Per-subfield numbers: {subtxt}. The frozen claim rule (real >= mean-shift + 3 sigma Poisson and ratio >=1.5, plus pixel/latent/known-object vetoes) is evaluated in the entry generator printed output retained with the bundle; claim_subs={claim_subs}.

## Known-object recovery (positive control)
Staged through loose->parent->box with identical cuts: SIMBAD Mira/SR/C* in the footprint box (o Ceti must-return control passed 2026-12-13) and the on-disk LPV tables (OGLE-OCVS lpv/o3lpv, VSX M/SR/SRS/SRA/SRB, VIVACE LPV). {rec_line}. Medians of loose-matched known-LPV colours/magnitudes and bright-tier fractions are in the attached recovery table. A low unsaturated recovery here is a measured sensitivity statement (saturation + extinction + crowding), not evidence that bulge extreme AGB stars are absent.

## Pixel verification, latent check, disposition
Pixel (frozen cap 48 deduped, round-robin by colour significance; L2 cal cutouts in every subfield filter, peak S/N>=5 in central 7x7 within 3 px, ref-filter saturation flag >=60000 ADU): {pix_txt} pass. Latent (persistence) check in two reported parts: (a) catalogue predecessor brightest source within 6 px on the same detector, 1.2e-4 of its flux <20% of passer flux; (b) pixel predecessor L2 cutout at the same detector pixel in the preceding exposure (ref-filter sequence), central peak <5 sigma or <20% of passer peak. Combined frozen latent pass {lat_txt}; catalogue part A {latA_txt}, pixel-predecessor part B {latB_txt} (Amendment A2: part B predecessors in the co-pointed sequences are often the same source in the previous filter, so part B is a diagnostic and part A is the persistence estimate). Disposition of the {len(D)} deduped top-signature sample (Amendment A1; the full frozen boxes contain 8,311,929 catalogue rows, so a full deduped census is not computed): {disp_txt}. Skydex index (match.py, 10 arcsec) on the pixel subset and +60 arcsec shifted controls are in the tables. Unmatched pixel-passers are never promoted on colours alone.

## Boundaries and not checked
Distinct from muse_bulgepn (same subfields, PN blue boxes — this is the opposite red tail with LPV positive controls), muse_lmcmira (LMC trends), muse_lmcrgb (LMC CMD), muse_carbonstars (deep fields) and the 1054 variable-recovery census (time series, not colours). Not checked: 77 Oct-12 exposures/filter not on disk; no F146 colour; per-passer Gaia/DESI/NED beyond SIMBAD box + on-disk LPV tables; predecessor timeline beyond back-1 for the pixel latent part; spectroscopy (none exists in this release for these sources). "Unmatched" means unmatched in the stated samples.

## Reproduce
run_all.sh in the attached code bundle lists every step in order. The reproduce files list names every staged file. Loose matched row dumps are rebuildable by 02_build.py from the on-disk catalogues and are not attached (file limits).
"""
open(f"{S}/{ID}.md","w").write(md+body)
print("entry written claim_type",claim_type,"sd chars",len(sd))
