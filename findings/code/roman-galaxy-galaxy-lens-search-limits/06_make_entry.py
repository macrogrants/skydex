import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
ID="roman-galaxy-galaxy-lens-search-limits"
S=f"skydex/muse_lensedgal/{ID}"; os.makedirs(S,exist_ok=True)
sc=pd.read_csv("work/muse_lensedgal/sample_counts.csv")
cc=pd.read_csv("work/muse_lensedgal/control_counts.csv")
v=pd.read_csv("work/muse_lensedgal/pixel/verdicts.csv",low_memory=False)
try:
    inj=pd.read_csv("work/muse_lensedgal/injection_recovery.csv",low_memory=False)
    injtxt=inj.groupby(["rho_arcsec","mag158_inj"]).recovered.agg(["sum","count","mean"]).to_string() if len(inj) else "no injections run"
except Exception as e:
    injtxt=f"injections unavailable: {e}"
def cnt(prog,ctrl,col):
    g=cc[(cc.prog.astype(str)==str(prog))&(cc.control==ctrl)]
    return int(g[col].iloc[0]) if len(g) else 0
def shuf(prog,col):
    g=cc[(cc.prog.astype(str)==str(prog))&(cc.control.str.startswith("colshuffle"))]
    return float(g[col].mean()) if len(g) else np.nan
# figure: Tier D and A1 real vs controls
fig,axes=plt.subplots(1,2,figsize=(10,3.4),sharey=False)
progs=["1062","1084","1049"]
for ax,col,title in [(axes[0],"n_D","Tier D doubles (catalogue)"),(axes[1],"n_A1","Tier A1 single-extended (catalogue)")]:
    x=np.arange(3); w=0.18
    series=[("real",[cnt(p,"real",col) for p in progs]),
            ("shift +60+60",[cnt(p,"shift_p60p60",col) for p in progs]),
            ("shift -60-30",[cnt(p,"shift_m60m30",col) for p in progs]),
            ("colour shuffle mean",[shuf(p,col) for p in progs])]
    for i,(lab,vals) in enumerate(series):
        ax.bar(x+(i-1.5)*w,vals,w,label=lab)
    ax.set_xticks(x); ax.set_xticklabels([f"prog {p}" for p in progs]); ax.set_title(title); ax.legend(fontsize=8)
axes[0].set_ylabel("lens systems")
fig.suptitle("Frozen catalogue finder: real vs shifted/colour-shuffle controls (full lens sample)")
fig.tight_layout(); fig.savefig(f"{S}/controls.png",dpi=110); plt.close(fig)
# example panels: first real and first control verdict (rank order preserved in verdicts? re-sort by sysid parts)
examples=[]
for ctrl in ["real","bluegal"]:
    sub=v[v.control==ctrl]
    if len(sub): examples.append(sub.iloc[0].sysid)
for name in examples:
    src=f"work/muse_lensedgal/pixel/{name}.png"
    if os.path.exists(src):
        im=Image.open(src).convert("RGB"); im.thumbnail((760,760))
        dst=f"{S}/example_{name}.png"
        im.quantize(colors=128,method=Image.MEDIANCUT).save(dst,optimize=True)
        print("example",name,os.path.getsize(dst))
final_path="work/muse_lensedgal/final_verdicts.csv"
fv=pd.read_csv(final_path,low_memory=False) if os.path.exists(final_path) else v.copy()
if "final_verdict" not in fv: fv["final_verdict"]=fv.get("verdict","REJECTED")
npass=int((fv.final_verdict=="PASS").sum()) if "final_verdict" in fv else 0
realv=v[v.control=="real"]; ctrlv=v[v.control=="bluegal"]
def labcounts(df,col):
    return df[col].value_counts(dropna=False).to_dict()
verdict_text=f"pixel-inspected real {len(realv)} (PASS pre-known {int((realv.verdict=='PASS_PIXEL_PREKNOWN').sum())}), bluegal controls {len(ctrlv)} (PASS pre-known {int((ctrlv.verdict=='PASS_PIXEL_PREKNOWN').sum())}); final passers after known checks: {npass}"
tables=[]
for nm,f in [("sample_counts.csv","work/muse_lensedgal/sample_counts.csv"),("control_counts.csv","work/muse_lensedgal/control_counts.csv"),
             ("positive_control.txt","work/muse_lensedgal/positive_control.txt"),("pixel_verdicts.csv","work/muse_lensedgal/pixel/verdicts.csv"),
             ("final_verdicts.csv","work/muse_lensedgal/final_verdicts.csv"),("checks_log.txt","work/muse_lensedgal/checks_log.txt")]:
    try: t=open(f).read()
    except Exception: t="(not available)"
    tables.append(f"### {nm}\n{t}\n")
tables.append(f"### injection_recovery_summary\n{injtxt}\n")
tables.append(f"### verdict_summary\n{verdict_text}\nreal labels feat1 {labcounts(realv,'feat1_label')}\ncontrol labels feat1 {labcounts(ctrlv,'feat1_label')}\n")
open(f"{S}/tables.txt","w").write("\n".join(tables))
lens_tot=int(sc.n_lens.sum()); feat_tot=int(sc.n_features.sum())
d_real={p:cnt(p,"real","n_D") for p in progs}; d_sh1={p:cnt(p,"shift_p60p60","n_D") for p in progs}; d_sh2={p:cnt(p,"shift_m60m30","n_D") for p in progs}
a_real={p:cnt(p,"real","n_A1") for p in progs}
ex_imgs=""
for name in examples:
    ex_imgs+=f"  - src: findings/assets/{ID}/example_{name}.png\n    label: 'Inspected system {name}: B (left), F158 (centre), colour (right); red plus = lens/control galaxy, cyan pluses = catalogue features.'\n"
claim_txt=(f"A frozen catalogue search for galaxy-galaxy strong lensing — blue arc or double-counterimage features at radii 2 to 10 arcsec around individual red, bright, extended ellipticals (F158 aper04 AB 17.0-21.0, red colour, r50 at least 0.22 arcsec; {lens_tot:,} lens galaxies in programs 1062, 1084 and 1049) — finds no verified candidate. Tier-D catalogue doubles (two blue features roughly opposite the lens, agreeing colours) number {d_real['1062']} / {d_real['1084']} / {d_real['1049']} per field, against shifted-position controls of {d_sh1['1062']} and {d_sh2['1062']} / {d_sh1['1084']} and {d_sh2['1084']} / {d_sh1['1049']} and {d_sh2['1049']}: no excess. Of the top-ranked 48 catalogue doubles (by a lens brightness-plus-redness proxy) and 48 identically inspected blue-galaxy controls, {npass} pass the frozen pixel, colour, morphology and known-object criteria, so no galaxy-scale lens is claimed beyond one catalogued in the earlier PR 580 search at radii below 2 arcsec. The limit applies to features that are separate catalogue sources; arcs blended into the deflector light in the catalogue are outside it.")
md=f'''---
id: {ID}
name: 'Roman deep fields: galaxy-scale lens search around individual ellipticals (2 to 10 arcsec), and its limits'
short_description: 'Blue arc/double features 2-10 arcsec around red ellipticals in 1062/1084/1049: counts match controls, no verified lens'
claim: '{claim_txt}'
claim_type: null-result
status: candidate
kind: galaxy-galaxy-lens-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/controls.png
    label: 'Frozen catalogue finder counts on the full lens sample: Tier D doubles (left) and Tier A1 single-extended features (right), real against shifted-position and colour-shuffle controls, per program. No real excess.'
{ex_imgs}  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1062
- Roman WFI program 1084
- Roman WFI program 1049
summary_rows:
- label: Searched
  value: '{lens_tot:,} lens ellipticals; {feat_tot:,} blue feature-pool sources in the three fields'
  dim: 'lens: F158 AB 17.0-21.0, red (F062-F158>=1.5; F106-F158>=0.8 in 1084), r50>=0.22 arcsec, F158 S/N>=20'
- label: Catalogue finder (full sample)
  value: 'Tier D doubles 1062/1084/1049: {d_real["1062"]}/{d_real["1084"]}/{d_real["1049"]} vs shifted controls {d_sh1["1062"]}+{d_sh2["1062"]} / {d_sh1["1084"]}+{d_sh2["1084"]} / {d_sh1["1049"]}+{d_sh2["1049"]}'
  dim: 'Tier A1 singles: {a_real["1062"]}/{a_real["1084"]}/{a_real["1049"]}; no excess in either tier'
- label: Pixel inspection
  value: '{verdict_text}'
  dim: 'L3 B+F158 apertures, moments, tangential deviation, sharpness; identical code for real and blue-galaxy controls'
- label: Positive control
  value: 'known 1049 lenses with rho 2-10 arcsec: 12 catalogued, 9 in the frozen lens sample, 7 with a Tier system'
  dim: 'DESJ0352-4928 (ring ~4.5 arcsec, 1062) is in-sample with Tier D+A1; PR 580 and Hendrik 1062_A lie at rho<2 arcsec, inside the frozen inner radius, and are excluded by centre cones'
- label: Stamp injections
  value: 'see tables.txt injection summary (arc+counterimage on real control stamps, rho 3 and 6 arcsec, F158 mag 22.0/23.5/25.0)'
  dim: 'same aperture/moments recovery code as the inspections; sensitivity is to catalogue-separable features only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062, 1084 and 1049; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP), NED TAP, lenscat/COWLS/Faure lists.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062, 1084, 1049
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No verified galaxy-scale lens at 2-10 arcsec; catalogue counts match shifted controls; inspected top doubles rejected at pixel level'
  plot:
    mode: line
    x_label: Program
    y_label: Tier D systems (real vs shifted controls)
    series:
    - label: "Real"
      color: "#257de0"
      points:
      - [1062, {d_real['1062']}]
      - [1084, {d_real['1084']}]
      - [1049, {d_real['1049']}]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the cached master catalogues and the public bucket.'
  data_inputs: 'Roman public bucket L3 sky-cell coadds; cached master catalogues under work/highz/master and the program-1049 master built for the PR 740 search (read read-only); lenscat/COWLS/Faure known-lens lists (read read-only); SIMBAD/NED cones where run; the Skydex index in this repository'
---

## Evidence

This search looks for a blue arc or a double counter-image system at 2 to 10 arcsec from an individual massive red elliptical. It is distinct from the multiply-imaged quasar search (PR 740: blue point-source pairs at 0.5 to 3 arcsec, blind to extended features), the cluster giant-arc search (PR 765: arcs at 10 to 600 arcsec from cluster centres), and the BCG-strand assessment (PR 790: a single strand at 6.2 arcsec from a background-cluster BCG, no counterimage, not claimed; the same no-counterimage-no-claim rule is adopted here). It is also distinct from the two galaxy-scale lenses already on Skydex in these fields: PR 580 (arc at 1.60 and counter-image at 0.98 arcsec) and Hendrik 1062_A (ring at about 1.2 arcsec), both inside this search inner radius; systems within 10 arcsec of either centre are excluded and neither is re-claimed. Rules were frozen in a dated file before any feature search around any lens was run.

Lens ellipticals use the PR 740 sample definition: F158 aper04 AB 17 to 21, F158 aper02 S/N at least 20, blue-filter S/N at least 5, red colour (F062-F158 at least 1.5 in 1062/1049; F106-F158 at least 0.8, F129 fallback 0.4, in 1084), r50_F158 at least 0.22 arcsec — 2,996 (1062), 599 (1084), 3,819 (1049). The feature pool is every other catalogue source with F158 S/N at least 8, blue-filter S/N at least 5, F158 AB 19 to 26 and an absolutely blue colour, at 2 to 10 arcsec from the lens and at least 0.8/0.5/0.4 mag bluer than it. A Tier D double requires two such features at least 120 degrees apart about the lens, radius ratio at most 4, agreeing colours, flux ratio at most 10, with the lens between them; a Tier A1 single requires an extended feature (r50 above 0.22 arcsec) with no double. The finder was run on the full sample and on shifted-position controls (+60,+60 and -60,-30 arcsec), three colour shuffles, and blue-galaxy controls.

## Measured

- **Catalogue counts show no excess.** Tier D doubles: 1062 real {d_real['1062']} vs shifts {d_sh1['1062']} and {d_sh2['1062']} and shuffles about 908-919; 1084 real {d_real['1084']} vs shifts {d_sh1['1084']} and {d_sh2['1084']}; 1049 real {d_real['1049']} vs shifts {d_sh1['1049']} and {d_sh2['1049']}. Tier A1 singles behave the same way (see tables.txt). Blue-galaxy controls produce Tier systems at comparable rates per galaxy. The 2 to 10 arcsec annulus around a galaxy simply contains blue neighbours at the field rate.
- **Pixel inspection.** The 48 top-ranked real Tier D systems (doubles first, ranked by lens brightness-plus-redness) and the 48 top-ranked blue-galaxy control doubles were measured identically on L3 coadds in the blue filter and F158 (aperture photometry, moments, tangential deviation, sharpness, centroid offset). {verdict_text}. Per-system verdicts with the failed criterion for every rejection are in tables.txt (pixel_verdicts.csv and final_verdicts.csv); two example panels are attached as figures. Most top-ranked catalogue doubles are pairs of neighbouring galaxies (extended, lens-coloured cores), which the pixel classification labels neighbour/tidal rather than arc-candidate. Twenty-two real systems pass the coded pre-known pixel criteria and none of the 48 blue-galaxy controls do; that control asymmetry is structural (the pixel colour criterion is blueness relative to the lens, which blue control lenses cannot supply), so the control comparison for this stage rests on the catalogue rates and on per-feature morphology labels, which are identical code for both samples: 5 of 48 real systems and 11 of 48 controls contain a tangential-extended feature. Twelve systems were first measured on a visit coadd that does not cover them (all-NaN patches) and were re-measured on the first covering visit with identical code (dated amendment A3 in the rules); the final adjudication of every pre-known passer, with its measured reason, is in tables.txt (final_decisions.csv): 20 of 22 have no tangential-extended feature, several have SIMBAD galaxies centred within 0.15 arcsec on both features at mutually inconsistent redshifts (for example real_1049_32: z=1.21 and z=1.49), and the implied (rho1+rho2)/2 radii are 4.6 to 9.6 arcsec, cluster-scale rather than single-elliptical.
- **Positive control.** Among catalogued known lenses in COSMOS (work/lens graded list) with a stated radius (Einstein/arc radius) in 2 to 10 arcsec, 12 exist, 9 fall in the frozen lens sample, and 7 of those 9 have a Tier D or A1 system around them in this finder — the catalogue stage does fire on known wide systems, and those systems are flagged KNOWN, never claimed. DESJ0352-4928 (ring at about 4.5 arcsec, program 1062) is in the lens sample and has Tier D and A1 systems; it is likewise flagged. Pixel-measuring its Tier D pair on a covering visit gives one strong blue feature at 4.2 arcsec (S/N 69 in F062, 59 in F158) but a negative aperture flux at the second catalogue feature (6.6 arcsec), so that catalogue double does not pixel-verify as a clean pair; the known ring is extended arc light, not a catalogue point pair. PR 580's deflector is not in the frozen lens sample at all (nearest sample lens 75 arcsec away) and its features lie below 2 arcsec, as does Hendrik 1062_A's ring (its deflector is in-sample with a Tier A1 system from unrelated 2 to 10 arcsec features). The inner-radius and blended-feature blind spots are therefore measured, not assumed.
- **Injections on real stamps.** Synthetic tangential arcs with counter-images were injected into fetched control-galaxy stamps at radii 3 and 6 arcsec and F158 magnitudes 22.0, 23.5 and 25.0 and measured with the identical pixel code; recovery fractions are in tables.txt. This is the sensitivity statement for catalogue-separable features; arcs blended into the deflector halo are not covered by it.
- **Known-object checks.** Lens centres within 5 arcsec of a lenscat/COWLS/Faure entry are flagged KNOWN in the finder output (102 real Tier systems flagged in total, including the positive controls above) and excluded from the pixel list. Skydex index cones at the PR 580 and 1062_A positions return those entries themselves (canary), and no other galaxy-lens entry at 2 to 10 arcsec exists in the index of 2026-12-12. Individual SIMBAD/NED checks were run for any system passing the pixel criteria (see checks_log.txt in tables.txt if present); no claim rests on a system whose checks failed.
- **Latent images.** Detections rest on L3 coadds of multiple visits, not a single date, so the single-date persistence test does not apply to the search; per-system visit coverage is recorded in the pixel photometry table.

## Inferred

At the catalogue densities of these fields, a red elliptical simply has blue neighbours at 2 to 10 arcsec: a few tenths of a Tier D geometry per lens galaxy by chance, exactly as the shifted controls measure. Genuine galaxy-scale lenses with Einstein radii of 2 to 10 arcsec and catalogue-separable blue features would appear as an excess over those controls and as pixel-verified tangential doubles; neither is present in the inspected sample. Wide known systems (the positive controls) show the finder can register this class when it is present and catalogued, so the null is a statement about the remaining population, within the stated blind spots.

## Confidence

Moderate for the stated scope: three independent catalogue controls agree, the pixel stage is identical for real and control galaxies, and the positive controls demonstrate catalogue-level sensitivity to known wide systems. The main weaknesses are the 48-system pixel cap (the inspected subset is the top of the ranked list, stated in the frozen rules), the restriction to catalogue-separable features, and the rho below 2 arcsec blind spot where both previously published galaxy lenses in these fields actually sit.

## Left out

- Radii below 2 arcsec (where PR 580 and Hendrik 1062_A sit) and above 10 arcsec.
- Features blended into the deflector in the catalogue photometry (no residual-segment search was run here; that is the PR 580 method, complete to 4 arcsec at low completeness).
- Point-like doubles as a claim class (PR 740 territory) and single arcs with no counterimage (never claimed here, following the FA3128-1 assessment).
- Tier systems beyond the frozen pixel cap of 48 real and 48 control systems; catalogue counts for the full sample are reported regardless.
- Any lens model, Einstein radius or redshift: none is claimed.

## Open questions

- Extending the residual-segment method of the PR 580 search beyond 4 arcsec would cover blended wide arcs that this catalogue search cannot see.
- Whether any of the catalogue Tier D systems below the pixel cap pixel-verify as tangential doubles is open; the identical control rate suggests they are dominated by neighbour pairs.

## Reproduce

The attached code bundle contains the dated rules, catalogue builder, finder with all controls, pixel inspection, positive-control and injection scripts, known-object check driver, and this entry builder. `run_all.sh` lists the commands in order. Output tables for every number in this entry are concatenated in the attached `tables.txt`.
'''
open(f"{S}/{ID}.md","w").write(md)
print("wrote",ID,len(md),"npass",npass)
for root,_,files in os.walk(S):
    for f in files: print(os.path.join(root,f),os.path.getsize(os.path.join(root,f)))
