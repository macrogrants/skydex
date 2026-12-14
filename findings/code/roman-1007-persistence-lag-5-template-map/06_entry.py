import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag5maps1007/"; D=ROOT+"/skydex/muse_lag5maps1007/"
os.makedirs(D,exist_ok=True)
ID="roman-1007-persistence-lag-5-template-map"
R=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
P=pd.read_csv(W+"planted.csv"); DEC=pd.read_csv(W+"decay_table.csv"); S=json.load(open(W+"summary.json"))
AUD=open(W+"audit.txt").read()
def ov(lag,batch,smp,df=None):
    df=R if df is None else df
    if "lag" in df.columns:
        q=df[(df.level=="overall")&(df.lag==lag)&(df.batch==batch)&(df["sample"]==smp)]
    else:
        q=df[(df.level=="overall")&(df.batch==batch)&(df["sample"]==smp)]
    return q.iloc[0] if len(q) else None
def fmt(q):
    if q is None or not bool(q.measured): return "unmeasured (fewer than 15 valid centre stamps)"
    return "mean-stack A02 %.0f +/- %.0f nJy (n=%d valid centre stamps, %s under the frozen rule)"%(q.A02_raw_nJy,q.A02_raw_sigma,int(q.n_centre_valid),"DETECTED" if bool(q.detected) else "not detected, reported as a limit")
def detcount(batch,smp):
    q=R[(R.level=="det_pooled")&(R.lag==5)&(R.batch==batch)&(R["sample"]==smp)]
    return int(q.detected.sum()),int(q.measured.sum())
def dec(batch,smp,kind):
    q=DEC[(DEC.kind==kind)&(DEC.lag==5)&(DEC.batch==batch)&(DEC["sample"]==smp)]
    return q.iloc[0] if len(q) else None
try:
    R1=pd.read_csv(ROOT+"/work/muse_1007persistencemap/templates_table.csv")
    lag1txt="; ".join("Sample %s %s %s"%(b,s,fmt(ov(1,b,s,R1))) for b,s in (("A","primary"),("A","bright"),("A","nullpop"),("C","primary")))
except Exception as e:
    lag1txt="unavailable (%s)"%e
try:
    S23=json.load(open(ROOT+"/work/muse_lag2maps1007/summary.json"))
    lag23txt="; ".join("%s %s %s mean A02 %.0f +/- %.0f nJy (median-stack %.0f, n=%d, detected %s)"%(k.split("_")[0],k.split("_")[1],k.split("_")[2],v["A02_raw"],v["sigma"],v["A02_median"],v["n"],v["detected"]) for k,v in S23.items() if k.startswith("lag"))
except Exception as e:
    lag23txt="unavailable (%s)"%e
try:
    S4=json.load(open(ROOT+"/work/muse_lag4maps1007/summary.json"))
    lag4txt="; ".join("%s %s mean A02 %.0f +/- %.0f nJy (median-stack %.0f, n=%d, detected %s)"%(k.split("_")[1],k.split("_")[2],v["A02_raw"],v["sigma"],v["A02_median"],v["n"],v["detected"]) for k,v in S4.items() if k.startswith("lag4_"))
except Exception as e:
    lag4txt="unavailable (%s)"%e
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(froz.ratio.median()) if len(froz) else np.nan; fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()) if len(froz) else np.nan
bmed=float(bright.ratio.median()) if len(bright) else np.nan; bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean()) if len(bright) else np.nan
fpass=bool(np.isfinite(fstack) and 0.80<=fstack<=1.25)
bp=bool(np.isfinite(bmed) and 0.80<=bmed<=1.25)
def crowd_str(smp):
    q=R[(R.level=="crowd")&(R.lag==5)&(R["sample"]==smp)]
    return "; ".join("%s mean %.0f +/- %.0f nJy (median-stack %.0f, paired %.0f, n=%d)"%(r.group,r.A02_raw_nJy,r.A02_raw_sigma,r.A02_median_stack_nJy,r.paired_median_A02_nJy,int(r.n_centre_valid)) for r in q.itertuples())
def radstr(batch,smp):
    q=RAD[(RAD.level=="overall")&(RAD.lag==5)&(RAD.batch==batch)&(RAD["sample"]==smp)].sort_values("rlo")
    return ", ".join("%.1f (%.0f-%.0f px)"%(r.signal_raw,r.rlo,r.rhi) for r in q.itertuples())
parts=[]
for batch,smp,lab in (("A","primary","Sample A primary saturated AB16-18"),("A","bright","Sample A bright saturated AB<16"),("A","nullpop","Sample A null unsaturated AB19-21"),("C","primary","Sample C primary"),("C","bright","Sample C bright"),("C","nullpop","Sample C null")):
    q=ov(5,batch,smp); parts.append("lag5 %s: %s, median-stack A02 %.0f nJy, paired median %.0f nJy, control A02 %.0f nJy"%(lab,fmt(q),q.A02_median_stack_nJy,q.paired_median_A02_nJy,q.A02_ctrl_raw_nJy))
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-5 persistence latent template maps for program 1007, extending the lag-1 maps product (roman-1007-persistence-latent-template-maps), the lag-2/lag-3 maps product (roman-1007-persistence-lag-2-lag-3-template-maps) and the lag-4 maps product (roman-1007-persistence-lag-4-template-map) on the same Sample A/C predecessor sequences: Sample A 16 same-filter visit jumps and Sample C 7 cross-filter filter-block boundaries, reported separately and never pooled with each other. Lag 5 here is the exposure five steps after the predecessor in inventory order, repeat 1 of the following visit (the successor visit has only four repeats, so no repeat 5 exists; cumulative predecessor shifts 342-623 arcsec Sample A and about 1363 arcsec Sample C; lag-5 gaps 7.42-8.12 min Sample A and 7.69-8.32 min Sample C; same successor filter and exposure time as the lag-1 successor for all 23 pairs). Lags 1-4 are not re-stamped and their published amplitudes are quoted for decay context. "
+"; ".join(parts)+
". Lag-5 Sample-A primary per-detector groups pass the frozen rule in %d of %d measured detectors. The frozen latent-level planted test (expected A02 10/20/40 nJy, n=%d, levels kept identical to the lag-2/3/4 maps for comparability) gives stack ratio %.2f and median ratio %.2f against the frozen stack band 0.80-1.25 (%s); a supplementary bright planted set gives median ratio %.2f and stack ratio %.2f (%s), as run."%(
detcount("A","primary")[0],detcount("A","primary")[1],len(froz),fstack,fmed,("PASS" if fpass else "FAIL"),bmed,bstack,("PASS-order" if bp else "FAIL-order")))
claim=claim.replace("'","")
short="1007 lag-5 latent template maps: A primary A02 %.0f nJy, null %.0f nJy, limits as tabulated"% (ov(5,"A","primary").A02_raw_nJy, ov(5,"A","nullpop").A02_raw_nJy)
assert len(short)<=120, (len(short),short)
files_code=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("run_stack.sh","Resume-safe gated launcher for the stamp extraction step (per-image files skipped if present)"),
("RULES.md","Frozen dated rules (2026-12-14) with pair audit and scope limits, written before any lag-5 successor pixel stamp was read for this task"),
("00_audit_pairs.py","Header-only lag-5 pair audit from the published program 1007 exposure inventory"),
("01_select.py","Target selection reusing the lag-1 maps predecessor pool with frozen catalogue-only lag-5 contamination exclusions (Sample-C lag-1 to lag-4 intervening flags and lag-5 successor flags for all rows computed from the L4 catalogues by the identical test) and lag-5 crowding covariates"),
("02_stack.py","Level-2 range-read lag-5 successor stamp extraction (centre plus two shifted controls per target)"),
("stamps_lib.py","Frozen 41 by 41 stamp extraction, sky ring and aperture definitions"),
("03_templates.py","Frozen mean-stack lag-5 template maps, median and paired diagnostics, aperture amplitudes, bootstrap errors, crowding splits and detection rule"),
("03d_decay.py","Decay ratios against the published lag-1, lag-3 and lag-4 template amplitudes, and paired per-target diagnostic against the lag-1 aperture scalars"),
("04_planted.py","Planted latent recovery at lag-5 levels (frozen set, stack-ratio verdict) plus supplementary bright set"),
("05_fig.py","Figure script (template maps, per-detector amplitudes, radial profiles)"),
("06_entry.py","Generator of this entry"),
("catread.py","Remote parquet column reader used for the successor catalogues"),
("calio.py","HTTP range reader for Level-2 cal images")]
repro=""
for fn,lab in files_code: repro+="  - path: findings/code/%s/%s\n    label: '%s'\n"%(ID,fn,lab.replace("'",""))
assets=[("fig1_maps.png","Lag-5 template maps: Sample-A pooled primary mean (headline) and median, bright and null-population mean maps, and Sample-C pooled primary mean and median maps, common colour scale"),
("fig2_detectors.png","Per-detector Sample-A lag-5 template amplitudes: normalised primary (top) and raw primary, bright and null A02 (bottom), with bootstrap errors"),
("fig3_radial.png","Pooled radial profiles for the lag-5 template maps"),
("tables.txt","Lag-5 template amplitude tables (overall, per-detector, crowding splits, decay ratios, radial profiles for the pooled groups, planted recovery and the pair audit)")]
for fn,lab in assets: repro+="  - path: findings/assets/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
ntot=int(S["n_targets"]); nimg=int(S["n_images"]); nvalid=int(S["n_centre_valid"])
def rows_txt():
    out=[]
    for batch in ("A","C"):
        lab="Sample A same-filter" if batch=="A" else "Sample C cross-filter"
        q=ov(5,batch,"primary"); qb=ov(5,batch,"bright"); qn=ov(5,batch,"nullpop")
        d=dec(batch,"primary","template_median_ratio")
        out.append("- label: 'Lag 5 %s primary template (saturated AB16-18)'\n  value: '%s'\n  dim: 'Median-stack A02 %.0f nJy, paired %.0f nJy, control %.0f nJy; template-median ratio to lag 1 %.2f (bright %s; null %s)'"%(lab,fmt(q),q.A02_median_stack_nJy,q.paired_median_A02_nJy,q.A02_ctrl_raw_nJy,float(d.ratio_median),fmt(qb).split(",")[0],fmt(qn).split(",")[0]))
    return "\n".join(out)
entry="""---
id: %s
name: 'Program 1007 persistence lag-5 latent template maps'
short_description: '%s'
claim: '%s'
claim_type: measurement
status: candidate
kind: persistence-lag5-template-maps
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/%s/fig2_detectors.png
    label: 'Per-detector lag-5 template amplitudes for Sample A (normalised primary top; raw primary, bright and null-population A02 bottom), with bootstrap errors.'
  - src: findings/assets/%s/fig3_radial.png
    label: 'Pooled radial profiles: Sample-A primary, bright and null signal at lag 5, Sample-C primary signal, and the lag-5 Sample-A control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/%s/fig1_maps.png
  figure_caption: 'Lag-5 latent template maps for program 1007 (centre stack minus shifted-control stack). Top row: Sample-A pooled primary mean (headline), primary median and bright mean maps. Bottom row: Sample-A null-population mean map, Sample-C primary mean map and Sample-C primary median map. Common colour scale in nJy per pixel, set from the lag-5 Sample-A primary centre.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1007 Kepler-field mosaic lag-5 latent template maps
- 1007 Sample-A separated-pointing lag-5 sequences
- 1007 Sample-C cross-filter boundary lag-5 sequences
summary_rows:
- label: 'Pair audit and searched sample'
  value: 'Samples A (16 sequences) and C (7) extended to lag-5 successors (repeat 1 of the following visit); %d lag-5 target rows, %d successor detector-images, %d valid centre stamps'
  dim: 'Same successor filter and exposure time as lag 1 for all 23 lag-5 pairs, but a new pointing (header audit); Samples A and C never pooled'
%s
- label: 'Per-detector coverage (Sample A primary)'
  value: 'Lag 5 %d of %d measured detectors pass the frozen rule'
  dim: 'Detector, sequence and filter partially confounded (rotating blocks of six); no hardware correction recommended'
- label: 'Planted recovery at lag-5 levels'
  value: 'Frozen set (10/20/40 nJy expected) stack ratio %.2f, median ratio %.2f, frozen stack band 0.80-1.25 gives %s; bright set median %.2f, stack %.2f (%s)'
  dim: 'n=%d frozen and n=%d bright plants in real lag-5 successor images; single-stamp scatter exceeds the frozen levels, so the stack ratio is the frozen level verdict'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007 (Kepler-field mosaic, 17 pointings by 8 filters by 4 repeats); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor pool reuses the published lag-1 template-maps target pool (read-only); lag-5 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Program 1007 lag-5 latent templates: Sample-A primary A02 %.0f nJy (mean stack)'
reproduce:
  command: 'sh findings/code/%s/run_all.sh'
  files:
%s---

## Evidence

The lag-1 product for this field is `roman-1007-persistence-latent-template-maps` (muse_1007persistencemap), whose RULES state lags 2-4 excluded; its published overall amplitudes read at generation time are: %s. The lag-2/lag-3 product `roman-1007-persistence-lag-2-lag-3-template-maps` (muse_lag2maps1007) excludes lag 4 from its frozen scope; its summary on disk at generation time reads: %s. The lag-4 product `roman-1007-persistence-lag-4-template-map` (muse_lag4maps1007) covers lag 4 only, its summary on disk at generation time reads: %s. The bracket measurement PR1425 (`roman-1007-persistence-latent-measurement`) reports Sample-A saturated AB<15 centre medians of 192, 74, 38, 27 nJy at lags 1-4 (aperture scalars, not maps) and no Sample-C lag>=2 measurement. The deep-field lag>=4 map product (muse_lag4mapsdeep, lags 4-9 for 1049/1062/1084) and the Kepler lag-4 product (1087 only) cover disjoint programs. This entry is the 1007 lag-5 map product; lags 1-4 amplitudes are quoted, not re-stamped.

## Measured

- **Pair audit (headers only, frozen before any lag-5 stamp).** Program 1007 visits have exactly four repeats (136 visits, repeats 1-4; no repeat 5 exists), so the lag-5 successor is defined here as the exposure five steps after the predecessor in inventory order: repeat 1 of the visit following the lag-1 successor visit. For all 23 pairs (16 Sample A, 7 Sample C) it has the same filter and exposure time as the lag-1 successor, but a new pointing: separation from the lag-1 pointing is 114 arcsec or 499 arcsec (Sample A, by sequence type) and 228 arcsec (Sample C); cumulative separation from the predecessor is 342-623 arcsec (Sample A) and about 1363 arcsec (Sample C). Header gaps from predecessor are 7.417-8.124 min (Sample A) and 7.687-8.316 min (Sample C). This geometry change at the lag-5 boundary (lags 1-4 share the successor-visit pointing; lag 5 does not) is stated wherever lag-5 amplitudes are compared with lags 1-4.
- **Sample (frozen).** The predecessor pool is exactly the lag-1 maps pool (3,474 targets: Sample A primary 443, bright 949, nullpop 1,145; Sample C primary 161, bright 359, nullpop 417). Catalogue-only lag-5 contamination exclusions (intervening lags 1-4 within 3 px, or the lag-5 successor within 2.5 px above threshold) leave %d lag-5 target rows over %d successor detector-images (%d valid centre stamps). Sample-C intervening flags for lags 1-4 and the lag-5 successor flags for all rows were computed from the L4 catalogues by the identical nearest-source test in 01_select.py (counts in the audit table). No target was selected on its successor pixels.
- **Stamps and stacks.** Identical to the lag-1/2/3/4 maps: 41 by 41 px Level-2 successor stamps at the integer predecessor pixel, ring-median sky, DQ masking, shifted controls at (+37,-29) and (-29,+41) px in the same image, same validity rules, mean centre-minus-control stack as the frozen headline estimator, median stack and per-target paired median as diagnostics, bootstrap errors (200 resamples, fixed seed). Measured requires at least 15 valid centre stamps; detected requires mean A02 positive and above 3 sigma, control-only A02 within 3 sigma of zero, median-stack and paired-median A02 positive, plus (Sample-A pooled overall primary/bright) a positive symmetric-clean mean A02.
- **Pooled templates at lag 5 (mean stack headline).** %s
- **Decay against lags 1, 3 and 4 (diagnostic).** Template-median ratios (lag-5 median-stack A02 over the published lag-1, lag-3 and lag-4 median-stack A02) and paired per-target ratios against the lag-1 aperture scalars (restricted to lag-1 paired A02 above 30 nJy) are tabulated in decay_table (in tables.txt): Sample-A primary template-median ratio to lag 1 is %.2f (to lag 3 %.2f, to lag 4 %.2f); Sample-C primary %.2f (to lag 3 %.2f, to lag 4 %.2f). Radial profile of the lag-5 Sample-A primary mean signal (nJy per pixel) is %s. Elapsed time, lag count and (from lag 5) successor pointing are confounded; no decay law is fit here.
- **Per-detector, per-filter and per-sequence amplitudes** are tabulated with the same estimators and flags. Sample-A primary detectors pass the frozen rule in %d of %d measured at lag 5. Across all defined groups at lag 5, %d of %d measured groups pass the frozen rule (the single passer is a per-detector bright group, tabulated with the multiple-groups caveat and not claimed as a pooled template). Detector, sequence and filter are partially confounded (rotating blocks of six), so no per-axis correction is recommended.
- **Crowding splits (Sample A, mandatory).** Primary: %s. Bright: %s.
- **Planted recovery at lag-5 levels (reported as run).** Empirical stamps scaled to expected A02 10/20/40 nJy (12 per image, %d) plus a bright supplementary set (%d) were planted into three real lag-5 Sample-A successor detector-images. Frozen verdict (stack ratio in 0.80-1.25): stack %.2f, median ratio %.2f, %s. Bright set: median %.2f, stack %.2f, %s. The 1007 lag-1 planted experience (single-stamp scatter 100-200 nJy) is why the stack ratio is the frozen verdict at these levels.

## Inferred

In map form, the 1007 latent at lag 5 (five separated exposures after the predecessor, in the following visit) is the tabulated per-(batch, sample) template, and at lag 5 it is a limit, not a pooled detection: no pooled overall group passes the frozen rule, the Sample-A primary mean stack is negative (median stack about 1 nJy), and the median and paired diagnostics for the saturated groups are small positives, so any central latent five exposures after a saturated predecessor in this field is at or below the tabulated mean-stack amplitudes (bright median-stack diagnostic 17 nJy Sample A, 15 nJy Sample C). For subtracting or flagging latents five separated exposures after a saturated predecessor in this field, these lag-5 limits are the recommended form, restricted to groups that are measured (and, where a detection is claimed, pass the frozen rule). Nothing is inferred about lag>=6, same-pointing repeats, or other programs from these maps.

## Confidence

Confidence rests on the frozen rule as written, applied per (batch, sample) group with the shifted controls, the null population and the planted recovery reported alongside every headline amplitude. Where the frozen planted stack verdict or a group gate fails, the entry says so and the amplitudes are limits, not detections. Sample-A and Sample-C values are never pooled, and confounding among detector block, sequence, filter, successor pointing (at lag 5) and elapsed time is stated wherever pooled values are quoted.

## Left out

- Lag 1-4 re-measurement (published templates quoted for decay ratios) and lag>=6 (out of frozen scope).
- Same-pointing within-visit predecessor repeats (latent under its own star), excluded as in the lag-1 maps.
- Any pooled A+C amplitude.
- Predecessor peak-pixel fluence (saturation flag plus kron AB, as in the lag-1 maps and PR1425); sub-pixel structure below integer-centre rounding.
- The full stamp cube (scripts rebuild it from the public bucket); every staged file is named in reproduce.

## Open questions

- Lag>=6 separated-successor maps do not exist for this field; lag 6 would be repeat 2 of the lag-5 (following) visit.
- A fluence-normalised lag-5 template (predecessor Level-2 stamps) would test whether per-detector spread tightens.

## Reproduce

The attached code bundle contains the dated frozen rules (header pair audit including the lag-5 geometry definition, frozen stacking, shifted controls, null population, planted levels), the selection with catalogue-only contamination exclusions, the Level-2 range-read stamp extraction, the lag-5 template construction with diagnostics and crowding splits, the decay diagnostics, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. All tables are concatenated in the attached tables.txt; the full per-group radial profiles are rebuilt by 03_templates.py.
""" % (ID,short,claim,ID,ID,ID,ntot,nimg,nvalid,rows_txt(),
    detcount("A","primary")[0],detcount("A","primary")[1],
    fstack,fmed,("PASS" if fpass else "FAIL"),bmed,bstack,("PASS-order" if bp else "FAIL-order"),len(froz),len(bright),
    ov(5,"A","primary").A02_raw_nJy,ID,repro,
    lag1txt,lag23txt,lag4txt,
    ntot,nimg,nvalid,
    "; ".join(parts),
    float(dec("A","primary","template_median_ratio").ratio_median),float(dec("A","primary","template_median_ratio_to_lag3").ratio_median),float(dec("A","primary","template_median_ratio_to_lag4").ratio_median),
    float(dec("C","primary","template_median_ratio").ratio_median),float(dec("C","primary","template_median_ratio_to_lag3").ratio_median),float(dec("C","primary","template_median_ratio_to_lag4").ratio_median),
    radstr("A","primary"),
    detcount("A","primary")[0],detcount("A","primary")[1],int(R.detected.sum()),int(R.measured.sum()),
    crowd_str("primary"),crowd_str("bright"),
    len(froz),len(bright),fstack,fmed,("PASS" if fpass else "FAIL"),bmed,bstack,("PASS-order" if bp else "FAIL-order"))
open(D+ID+".md","w").write(entry)
with open(W+"tables.txt","w") as f:
    f.write("### audit.txt (pair audit and selection counts, headers and catalogues only)\n"+AUD+"\n")
    rad=RAD[RAD.level=="overall"]
    det=R[R.level=="det_pooled"]; ovr=R[R.level=="overall"]; crw=R[R.level=="crowd"]
    for name,df in [("templates_table.csv overall groups (lag 5; mean stack, median stack, paired median, control stack, bootstrap errors, measured and detected flags)",ovr),
                    ("templates_table.csv per-detector groups (lag 5)",det),
                    ("templates_table.csv crowding splits (Sample A, lag 5)",crw),
                    ("decay_table.csv (template-median ratios to published lag 1, lag 3 and lag 4 and paired per-target diagnostics)",DEC),
                    ("radial_table.csv (overall pooled groups only; per-group profiles rebuilt by 03_templates.py)",rad),
                    ("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False,float_format="%.6g")); f.write("\n")
print("entry written",ID,"claim chars",len(claim),"short",short)
