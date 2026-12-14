import os, json
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_commissioningcrosstalk")+os.sep
SK=os.path.join(ROOT,"skydex","muse_commissioningcrosstalk")+os.sep; os.makedirs(SK+"assets",exist_ok=True)
ID="roman-commissioning-deep-crosstalk-coefficient-census"
SM=json.load(open(W+"summary.json")); PL=json.load(open(W+"planted_summary.json"))
G=pd.read_csv(W+"groups.csv"); P=pd.read_csv(W+"pairs.csv")
G["prog"]=G["prog"].astype(str); P["prog"]=P["prog"].astype(str)
def q(s): return "'"+str(s).replace("'","''")+"'"
def e3(v):
    try: return f"{float(v):.2e}"
    except Exception: return "nan"
def f0(v):
    try: return f"{float(v):.0f}"
    except Exception: return "nan"
def poolstr(prog,mapping):
    s=G[(G.group=="pooled_mapping_prog")&(G.prog==prog)&(G.mapping==mapping)]
    if not len(s): return "nan"
    r=s.iloc[0]
    return f"coeff {e3(r.coeff)} +/- {e3(r.se_coeff)}, DOM {f0(r.dom)} +/- {f0(r.se_dom)} nJy, n={int(r.n)}, gate={bool(r.gate)}"
def poolall(mapping):
    s=G[(G.group=="pooled_mapping_alldeep")&(G.mapping==mapping)]
    if not len(s): return "nan"
    r=s.iloc[0]
    return f"coeff {e3(r.coeff)} +/- {e3(r.se_coeff)}, DOM {f0(r.dom)} +/- {f0(r.se_dom)} nJy, n={int(r.n)}, gate={bool(r.gate)}"
Pprog=P[P.prog!="ALL"]; Pall=P[P.prog=="ALL"]
ndet=int(Pprog.gate.sum()); nt=int(len(Pprog)); n20=int((Pprog.n>=20).sum())
ndet_all=int(Pall.gate.sum()) if len(Pall) else 0
det=Pprog[Pprog.gate].sort_values("coeff",ascending=False)
detstr="; ".join(f"{r.prog} wfi{int(r.src_det):02d}->wfi{int(r.vic_det):02d} {r.mapping} coeff {e3(r.coeff)}" for r in det.itertuples()) if ndet else "none"
detall=Pall[Pall.gate].sort_values("coeff",ascending=False) if len(Pall) else Pall
detallstr="; ".join(f"wfi{int(r.src_det):02d}->wfi{int(r.vic_det):02d} {r.mapping} coeff {e3(r.coeff)}" for r in detall.itertuples()) if ndet_all else "none"
short="Deep fields 1049/1062/1084 crosstalk: per-detector-pair coefficients at four readout mappings vs shifted controls"
assert len(short)<=120,len(short)
T=pd.read_csv(W+"targets.csv"); S=pd.read_csv(W+"exposures_sample.csv")
if not PL.get("PASS") and (ndet or ndet_all):
    headnote="The planted test fails its frozen bounds, so every group is reported as a limit regardless of the gate. "
else:
    headnote=""
claim=(f"Measurement and bracketed limits only; no new source is claimed. {headnote}"
 f"Forced aperture photometry on simultaneous Level-2 exposures in the Roman commissioning deep fields (programs 1049, 1062 and 1084; "
 f"{len(S)} sampled exposures: 1049 two filters x 5, 1062 six filters x 2, 1084 five imaging filters x 2-7; {len(T)} catalogue source targets, "
 f"{int((T["sample"]=='bright').sum())} of them bright AB<17) measures, for every ordered detector pair in each program and each of four candidate "
 f"readout mappings (same, x-mirrored, y-mirrored, both-mirrored), the victim excess (victim aperture flux minus the mean of two shifted controls "
 f"at +37,-29 and -29,+41 px) divided by the source flux. Frozen gate per program-pair-mapping: at least 20 clean rows, diff-of-medians and paired "
 f"and coefficient medians positive, DOM over 3 bootstrap sigma, coefficient over 2 bootstrap sigma, and positive symmetric-clean DOM. "
 f"{ndet} of {nt} per-program pair-mapping groups pass ({n20} have n at least 20): {detstr}. The all-deep pooled grouping passes {ndet_all} of {len(Pall)} groups: {detallstr}. "
 f"Pooled by mapping per program (bright): "
 + "; ".join(f"{pr} same ({poolstr(pr,'same')}), xmirror ({poolstr(pr,'xmirror')}), ymirror ({poolstr(pr,'ymirror')}), both ({poolstr(pr,'both')})" for pr in ["1049","1062","1084"]) + ". "
 f"All-deep pooled by mapping: same ({poolall('same')}); xmirror ({poolall('xmirror')}); ymirror ({poolall('ymirror')}); both ({poolall('both')}). "
 f"Per-filter, saturation, AB-bin and control-sample (mid AB 18-19, faint AB 19-20) coefficients use the identical gate and are tabulated; shifted controls are reported alongside. "
 f"Planted ghosts (real bright stamps scaled by 0, 5e-5 and 2e-4 into a victim image, one exposure per program) recovered with median ratio {PL.get('med_2e4',float('nan')):.2f} at 2e-4 and "
 f"{PL.get('med_pooled_nonzero',float('nan')):.2f} pooled nonzero (frozen PASS={PL.get('PASS')}); "
 f"{'the planted test passes, so pass-gate detections are not an artefact of the estimator' if PL.get('PASS') else 'the planted test fails, so every group is reported as a limit regardless of the gate'}. "
 f"Within-detector channel crosstalk is not measured here.")
files=[("run_all.sh","Commands in the order they were run"),
 ("RULES.md","Frozen dated rules (2026-12-14), written before any victim-detector flux was measured"),
 ("00_audit.py","Dedup and inventory audit before freezing"),
 ("01_manifest.py","Sample manifest from the read-only deep-field exposure inventories (42 exposures)"),
 ("02_select.py","Source-target selection by filter, program and saturation/AB sample from Level-4 catalogues"),
 ("02b_summary.py","Regenerates select_summary.txt from targets.csv (Amendment A2 mechanics)"),
 ("03_measure.py","Forced Level-2 photometry at source, all four victim mappings and shifted controls, for all 306 ordered detector pairs in each program"),
 ("05_planted.py","Planted-ghost recovery proof of the estimator at known coefficients 0, 5e-5 and 2e-4"),
 ("04_fit.py","Per-program per-pair, per-filter and control coefficients with bootstrap errors and the frozen gate"),
 ("06_fig.py","Coefficient heatmap and split figures"),
 ("07_entry.py","Generator of this entry and tables bundle"),
 ("calio.py","HTTP range reader for Level-2 cal images"),
 ("catread.py","HTTP range reader for Level-4 catalogue columns"),
 ("ap.py","Shared aperture photometry used by the measurement and the planted test"),
 ("gated_run.py","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)")]
assets=[("crosstalk_deep.png","Main figure: all-deep pooled per-detector-pair median coefficients x1e4 for the four readout mappings, frozen-gate passes dotted"),
 ("crosstalk_splits.png","Coefficient splits by program, filter and source-sample control for the four mappings"),
 ("tables.txt","Manifest and selection summaries, pooled, per-program per-pair, per-filter, saturation, AB-bin and aper04 coefficients with bootstrap errors and frozen gate outcomes")]
rep="\n".join(f"  - path: findings/code/{ID}/{n}\n    label: {q(l)}" for n,l in files)
rep+="\n"+"\n".join(f"  - path: findings/assets/{ID}/{n}\n    label: {q(l)}" for n,l in assets)
def crow(lab,val,dim): return f"- label: {q(lab)}\n  value: {q(val)}\n  dim: {q(dim)}"
rows=[crow("Searched",f"{len(S)} exposures (1049: 10, 1062: 12, 1084: 20), {len(S)*18} detector-exposures, {len(T)} targets","306 ordered detector pairs x 4 mappings x 3 programs; all 18 detectors simultaneous"),
 crow("Per-program pair-mapping detections (frozen gate)",f"{ndet} of {nt} groups ({n20} with n>=20)",detstr if ndet else "None pass; all are bracketed limits"),
 crow("All-deep pooled detections",f"{ndet_all} of {len(Pall)} groups",detallstr if ndet_all else "None pass; bracketed limits"),
 crow("Pooled coeff by program (same mapping)",f"1049 ({poolstr('1049','same')}); 1062 ({poolstr('1062','same')}); 1084 ({poolstr('1084','same')})","Victim excess over shifted-control mean, divided by source flux"),
 crow("All-deep pooled coeff, four mappings",f"same ({poolall('same')}); xmirror ({poolall('xmirror')}); ymirror ({poolall('ymirror')}); both ({poolall('both')})","Mirrored mappings are mutually controlling geometries"),
 crow("Planted recovery",f"median ratio {PL.get('med_2e4',float('nan')):.2f} at 2e-4; pooled nonzero {PL.get('med_pooled_nonzero',float('nan')):.2f}; PASS={PL.get('PASS')}","Real bright stamps scaled into an empty victim image, one exposure per program"),
 crow("Controls",f"faint/mid source samples and shifted controls tabulated; pooled shifted median {f0(SM.get('pooled_shift_med'))} nJy","Identical estimator on AB 18-19 and AB 19-20 sources")]
sr="\n".join(rows)
sampledesc=f"{len(S)} sampled exposures (1049: F062/F158 x 5 each; 1062: six filters x 2 each; 1084: F087 x 2, F106 x 3, F129 x 3, F158 x 7, F184 x 5; PRISM excluded), {len(S)*18} detector-exposures"
entry=f"""---
id: {ID}
name: 'Roman WFI detector-to-detector crosstalk in the commissioning deep fields 1049, 1062 and 1084: per-pair coefficients at four readout mappings'
short_description: {q(short)}
claim: {q(claim)}
claim_type: measurement
status: candidate
kind: crosstalk-coefficient-measurement
batch_count: {len(T)}
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/crosstalk_splits.png
    label: 'Coefficient splits by program, filter and source-sample control for the four candidate readout mappings, with bootstrap errors.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/crosstalk_deep.png
  figure_caption: 'All-deep pooled per-detector-pair median crosstalk coefficients (x1e4) for bright sources in programs 1049, 1062 and 1084, one panel per candidate readout mapping (same, x-mirrored, y-mirrored, both). Black dots mark pair-mappings passing the frozen detection gate in the pooled grouping. The victim excess is always measured against two shifted controls on the victim detector. Per-program coefficients are in tables.txt.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI deep-field detector-to-detector crosstalk coefficient census, programs 1049 1062 1084
summary_rows:
{sr}
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning deep-field programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'All 306 ordered detector pairs are tabulated per program for four mappings in tables.txt; a pair-mapping is a detection only if it passes every frozen gate arm'
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
{rep}
---

## Evidence

All 18 WFI detectors are read out together in every exposure, so an electrical signal from a bright source on one detector could appear at the corresponding readout position on another. Earlier project work tested this geometry (same pixel and its three mirror positions on the other 17 detectors) only as a vetting check for individual program-1062 candidates, and the within-detector 32-output readout geometry as a shape test; no per-detector-pair coefficient census exists for the deep fields. This entry measures the coefficient c(source->victim) = victim ghost flux / source flux for all 306 ordered detector pairs in each of programs 1049, 1062 and 1084, at the four candidate readout mappings (same pixel, x-mirrored 4087-x, y-mirrored 4087-y, both), because the detectors are not all mounted the same way round. Each victim measurement is paired with shifted controls at +37,-29 and -29,+41 px on the same victim detector, and the three non-geometric mappings act as mutual controls for whichever mapping is physical. The sample is frozen (exposure inventories only): {sampledesc}, with bright AB<17 primary sources and AB 18-19 / 19-20 control sources selected from Level-4 catalogues before any victim flux was measured. The coefficient is the operational aperture ratio: victim aperture excess divided by the measured source aperture flux in the same exposure and aperture; for saturated sources the source sum is truncated by saturation in the same way the readout signal is, and the unsaturated-source split gives the linear-regime coefficient alongside.

## Measured

- **Per-pair coefficients by program.** For each program-pair-mapping the estimator is the median ratio of (victim aperture flux minus shifted-control mean) to source aperture flux over clean rows, with a seeded bootstrap error; the diff-of-medians and its bootstrap error, the paired median, and the symmetric-clean DOM are tabulated for all {nt} per-program groups (plus the all-deep pooled grouping) in tables.txt. The frozen detection gate (n>=20 clean, DOM, paired and coefficient medians positive, DOM over 3 bootstrap sigma, coefficient over 2 bootstrap sigma, symmetric-clean DOM positive) is passed by {ndet} per-program groups ({detstr}) and {ndet_all} all-deep pooled groups ({detallstr}). The remaining groups are bracketed limits at the tabulated levels, and every coefficient is printed whether or not its group passes.
- **Pooled by mapping and program.** """ + "; ".join(f"{pr}: same ({poolstr(pr,'same')}); xmirror ({poolstr(pr,'xmirror')}); ymirror ({poolstr(pr,'ymirror')}); both ({poolstr(pr,'both')})" for pr in ["1049","1062","1084"]) + f""". All-deep pooled: same ({poolall('same')}); xmirror ({poolall('xmirror')}); ymirror ({poolall('ymirror')}); both ({poolall('both')}).
- **Per-filter, saturation and AB-bin splits.** Coefficients by program and filter, by saturation (catalogue bit 2 and pixel DQ), and by bright AB bin (<15, 15-16, 16-17) use the identical estimator and gate and are in tables.txt; no split is headlined unless it passes the same gate, and the figure shows all four mappings for each split.
- **Sign of the pooled values.** All pooled per-program and all-deep coefficients are slightly negative (all-deep from -4.1e-7 to -4.5e-7 across mappings, with |DOM| at most about 0.5 nJy): no positive pooled crosstalk is seen at any mapping, and the negative pooled values are reported as bracketed limits at those levels, not as negative crosstalk.
- **Controls.** Shifted-control medians are tabulated pooled and per group (pooled shifted median {f0(SM.get('pooled_shift_med'))} nJy on clean bright rows). The mid (AB 18-19) and faint (AB 19-20) source samples, run through the identical estimator, test flux scaling: a genuine electrical coefficient is brightness-independent in ratio and scales in DOM with source flux.
- **Planted recovery.** Real bright-star stamps (one exposure per program) scaled by 0, 5e-5 and 2e-4 were added at catalogue-clear pixels of a victim detector in the same exposure and recovered with the identical aperture/shift estimator: median recovered/expected {PL.get('med_2e4',float('nan')):.2f} at 2e-4, {PL.get('med_pooled_nonzero',float('nan')):.2f} pooled nonzero, frozen PASS={PL.get('PASS')}. {'The planted test passes, so pass-gate detections above are not an artefact of the estimator.' if PL.get('PASS') else 'The planted test fails its frozen bounds, so the gate outcomes above are reported as limits only.'}

## Inferred

Where a program-pair-mapping passes every frozen arm including the symmetric-clean DOM, its median ratio is the crosstalk coefficient for that ordered pair at that readout geometry in that program at the stated bootstrap level. Where it does not, the tabulated coefficient and DOM are limits: crosstalk at the headline level is excluded for that group under these exposures and source brightnesses. The pattern across the four mappings (which geometry, if any, carries the pooled signal) is itself the measurement of the readout correspondence; no mapping was selected post hoc per pair. No per-pair correction is recommended for pipeline use from these tabulated values alone.

## Confidence

Confidence is exactly the frozen gate outcome per group, backed by the shifted controls, the mirrored-geometry mutual controls, the brightness controls, and the planted proof. Per program 1224 pair-mapping tests are reported with a 3-sigma DOM arm, so of order one false pass per program is expected under the null; the count of passes is stated against that expectation in tables.txt and no threshold was changed after seeing the results.

## Left out

- Within-detector channel crosstalk (the 32 readout outputs of a single detector) is not measured here.
- Peak-pixel and r = 3.636 px coefficients are secondary diagnostics tabulated in the scripts and tables; the headline coefficient is the r = 1.818 px aperture ratio.
- Other programs (including 1061, covered by a separate per-field sibling agent) and persistence/latent coupling (a later-exposure, same-detector effect, separated here by construction since victim and source are simultaneous and on different detectors) are not pooled. No single-date faint source is claimed, so the predecessor-exposure latent test does not apply to a coefficient.

## Open questions

- Do any passing pairs form a pattern consistent with shared focal-plane readout electronics, and is the winning mapping the same in saturated-star fields?
- A Level-1 ramp study would separate a readout-sample coefficient from any charge-domain coupling.

## Reproduce

The attached code bundle contains the dated frozen rules, the audit, the sample manifest, the catalogue target selection, the forced Level-2 photometry at all four mappings with shifted controls, the planted-ghost proof, the coefficient fits with bootstrap errors and the frozen gate, the figure scripts, and run_all.sh listing the commands in order. Level-2 images and the row-level measurement table are not bundled (the scripts rebuild them from the public bucket); the full per-program per-pair coefficient table is in tables.txt.
"""
open(SK+ID+".md","w").write(entry)
parts=[]
for name,path in [("manifest_summary.txt",W+"manifest_summary.txt"),("select_summary.txt",W+"select_summary.txt"),("planted_summary.json",W+"planted_summary.json"),("summary.json",W+"summary.json"),("tables.txt",W+"tables.txt")]:
    parts.append(f"### {name}\n"+open(path).read())
open(SK+"assets/tables.txt","w").write("\n".join(parts))
print("wrote",ID,len(entry),"ndet",ndet,"ndet_all",ndet_all,"targets",len(T))
