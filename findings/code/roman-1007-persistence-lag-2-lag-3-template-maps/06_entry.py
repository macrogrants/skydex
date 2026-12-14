import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag2maps1007/"; D=ROOT+"/skydex/muse_lag2maps1007/"
os.makedirs(D,exist_ok=True)
ID="roman-1007-persistence-lag-2-lag-3-template-maps"
R=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
P=pd.read_csv(W+"planted.csv"); DEC=pd.read_csv(W+"decay_table.csv"); S=json.load(open(W+"summary.json"))
AUD=open(W+"audit.txt").read()
def ov(lag,batch,smp):
    q=R[(R.level=="overall")&(R.lag==lag)&(R.batch==batch)&(R["sample"]==smp)]
    return q.iloc[0] if len(q) else None
def fmt(q):
    if q is None or not bool(q.measured): return "unmeasured (fewer than 15 valid centre stamps)"
    return "mean-stack A02 %.0f +/- %.0f nJy (n=%d valid centre stamps, %s under the frozen rule)"%(q.A02_raw_nJy,q.A02_raw_sigma,int(q.n_centre_valid),"DETECTED" if bool(q.detected) else "not detected, reported as a limit")
def detcount(lag,batch,smp):
    q=R[(R.level=="det_pooled")&(R.lag==lag)&(R.batch==batch)&(R["sample"]==smp)]
    return int(q.detected.sum()),int(q.measured.sum())
def dec(lag,batch,smp,kind):
    q=DEC[(DEC.kind==kind)&(DEC.lag==lag)&(DEC.batch==batch)&(DEC["sample"]==smp)]
    return q.iloc[0] if len(q) else None
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(froz.ratio.median()) if len(froz) else np.nan; fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()) if len(froz) else np.nan
bmed=float(bright.ratio.median()) if len(bright) else np.nan; bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean()) if len(bright) else np.nan
fpass=bool(np.isfinite(fstack) and 0.80<=fstack<=1.25)
bp=bool(np.isfinite(bmed) and 0.80<=bmed<=1.25)
def crowd_str(lag,smp):
    q=R[(R.level=="crowd")&(R.lag==lag)&(R["sample"]==smp)]
    return "; ".join("%s mean %.0f +/- %.0f nJy (median-stack %.0f, paired %.0f, n=%d)"%(r.group,r.A02_raw_nJy,r.A02_raw_sigma,r.A02_median_stack_nJy,r.paired_median_A02_nJy,int(r.n_centre_valid)) for r in q.itertuples())
def radstr(lag,batch,smp):
    q=RAD[(RAD.level=="overall")&(RAD.lag==lag)&(RAD.batch==batch)&(RAD["sample"]==smp)].sort_values("rlo")
    return ", ".join("%.1f (%.0f-%.0f px)"%(r.signal_raw,r.rlo,r.rhi) for r in q.itertuples())
parts=[]
for lag in (2,3):
    for batch,smp,lab in (("A","primary","Sample A primary saturated AB16-18"),("A","bright","Sample A bright saturated AB<16"),("A","nullpop","Sample A null unsaturated AB19-21"),("C","primary","Sample C primary"),("C","bright","Sample C bright"),("C","nullpop","Sample C null")):
        q=ov(lag,batch,smp); parts.append("lag%d %s: %s, median-stack A02 %.0f nJy, paired median %.0f nJy, control A02 %.0f nJy"%(lag,lab,fmt(q),q.A02_median_stack_nJy,q.paired_median_A02_nJy,q.A02_ctrl_raw_nJy))
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 persistence latent template maps for program 1007, the lag>=2 extension of the lag-1 maps product (roman-1007-persistence-latent-template-maps), on the same Sample A/C geometry: Sample A 16 same-filter visit jumps (shifts 222-228 arcsec; lag-2 gaps 3.05-3.37 min, lag-3 gaps 4.31-4.73 min) and Sample C 7 cross-filter filter-block boundaries (shifts about 1353 arcsec; lag-2 gaps 3.37-3.63 min, lag-3 gaps 4.64-5.00 min), reported separately and never pooled with each other or across lags. Lag 1 is not re-stamped; published lag-1 amplitudes are quoted for decay ratios. "
+"; ".join(parts)+
". Lag-2 Sample-A primary per-detector groups pass the frozen rule in %d of %d measured detectors (lag-3 %d of %d). The frozen latent-level planted test at lag>=2 levels (expected A02 10/20/40 nJy, n=%d) gives stack ratio %.2f and median ratio %.2f against the frozen stack band 0.80-1.25 (%s); a supplementary bright planted set gives median ratio %.2f and stack ratio %.2f (%s), as run."%(
detcount(2,"A","primary")[0],detcount(2,"A","primary")[1],detcount(3,"A","primary")[0],detcount(3,"A","primary")[1],len(froz),fstack,fmed,("PASS" if fpass else "FAIL"),bmed,bstack,("PASS-order" if bp else "FAIL-order")))
claim=claim.replace("'","")
short="1007 lag-2/lag-3 latent template maps: lag2 A primary A02 %.0f nJy, lag3 %.0f nJy, nulls near zero"% (ov(2,"A","primary").A02_raw_nJy, ov(3,"A","primary").A02_raw_nJy)
assert len(short)<=120, (len(short),short)
files_code=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("RULES.md","Frozen dated rules (2026-12-14) with pair audit and scope limits, written before any lag-2 or lag-3 successor pixel stamp was read for this task"),
("00_audit_pairs.py","Header-only lag-2/lag-3 pair audit from the published program 1007 exposure inventory"),
("01_select.py","Target selection reusing the lag-1 maps predecessor pool with frozen catalogue-only lag-L contamination exclusions (Sample-C lag-2/3 flags computed from the L4 catalogues by the identical test) and per-lag crowding covariates"),
("02_stack.py","Level-2 range-read lag-2/lag-3 successor stamp extraction (centre plus two shifted controls per target)"),
("stamps_lib.py","Frozen 41 by 41 stamp extraction, sky ring and aperture definitions"),
("03_templates.py","Frozen mean-stack template maps per lag, median and paired diagnostics, aperture amplitudes, bootstrap errors, crowding splits and detection rule"),
("03d_decay.py","Decay ratios against the published lag-1 template amplitudes and paired per-target diagnostic against the lag-1 aperture scalars"),
("04_planted.py","Planted latent recovery at lag>=2 levels (frozen set, stack-ratio verdict) plus supplementary bright set"),
("05_fig.py","Figure script (template maps, per-detector amplitudes, radial profiles)"),
("06_entry.py","Generator of this entry"),
("catread.py","Remote parquet column reader used for the Sample-C lag-2/3 successor catalogues"),
("calio.py","HTTP range reader for Level-2 cal images")]
repro=""
for fn,lab in files_code: repro+="  - path: findings/code/%s/%s\n    label: '%s'\n"%(ID,fn,lab.replace("'",""))
assets=[("fig1_maps.png","Template maps by lag: lag-2 and lag-3 Sample-A pooled primary mean and median, bright and null mean maps, and Sample-C pooled primary mean maps, common colour scale"),
("fig2_detectors.png","Per-detector Sample-A template amplitudes by lag: normalised primary (top) and raw primary, bright and null A02 (bottom), with bootstrap errors"),
("fig3_radial.png","Pooled radial profiles by lag for the template maps"),
("tables.txt","All template amplitude tables by lag (overall, per-detector, crowding splits, decay ratios, radial profiles for the pooled groups, planted recovery and the pair audit)")]
for fn,lab in assets: repro+="  - path: findings/assets/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
ntot=int(S["n_targets"]); nimg=int(S["n_images"])
def rows_txt():
    out=[]
    for lag in (2,3):
        for batch in ("A","C"):
            lab="Sample A same-filter" if batch=="A" else "Sample C cross-filter"
            q=ov(lag,batch,"primary"); qb=ov(lag,batch,"bright"); qn=ov(lag,batch,"nullpop")
            d=dec(lag,batch,"primary","template_median_ratio")
            out.append("- label: 'Lag %d %s primary template (saturated AB16-18)'\n  value: '%s'\n  dim: 'Median-stack A02 %.0f nJy, paired %.0f nJy, control %.0f nJy; template-median ratio to lag 1 %.2f (bright %s; null %s)'"%(lag,lab,fmt(q),q.A02_median_stack_nJy,q.paired_median_A02_nJy,q.A02_ctrl_raw_nJy,float(d.ratio_median),fmt(qb).split(",")[0],fmt(qn).split(",")[0]))
    return "\n".join(out)
entry="""---
id: %s
name: 'Program 1007 persistence lag-2 and lag-3 latent template maps'
short_description: '%s'
claim: '%s'
claim_type: measurement
status: candidate
kind: persistence-lag2-lag3-template-maps
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/%s/fig2_detectors.png
    label: 'Per-detector lag-2 and lag-3 template amplitudes for Sample A (normalised primary top; raw primary, bright and null-population A02 bottom), with bootstrap errors.'
  - src: findings/assets/%s/fig3_radial.png
    label: 'Pooled radial profiles by lag: Sample-A primary, bright and null signal at lags 2 and 3, Sample-C primary signal, and the lag-2 Sample-A control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/%s/fig1_maps.png
  figure_caption: 'Lag-2 and lag-3 latent template maps for program 1007 (centre stack minus shifted-control stack). Top row: lag-2 Sample-A pooled primary mean (headline), primary median, bright mean and null-population mean maps. Bottom row: lag-3 Sample-A primary mean and median maps, lag-2 Sample-C primary mean map and lag-3 Sample-C primary mean map. Common colour scale in nJy per pixel, set from the lag-2 Sample-A primary centre.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1007 Kepler-field mosaic lag-2 lag-3 latent template maps
- 1007 Sample-A separated-pointing lag-2 lag-3 sequences
- 1007 Sample-C cross-filter boundary lag-2 lag-3 sequences
summary_rows:
- label: 'Pair audit and searched sample'
  value: 'Samples A (16 sequences) and C (7) extended to lag-2 and lag-3 successor-visit repeats; %d lag-target rows, %d successor detector-images'
  dim: 'Same visit and filter as the lag-1 successor for all 46 lag pairs (header audit); lags never pooled, Samples A and C never pooled'
%s
- label: 'Per-detector coverage (Sample A primary)'
  value: 'Lag 2 %d of %d and lag 3 %d of %d measured detectors pass the frozen rule'
  dim: 'Detector, sequence and filter partially confounded (rotating blocks of six); no hardware correction recommended'
- label: 'Planted recovery at lag>=2 levels'
  value: 'Frozen set (10/20/40 nJy expected) stack ratio %.2f, median ratio %.2f, frozen stack band 0.80-1.25 gives %s; bright set median %.2f, stack %.2f (%s)'
  dim: 'n=%d frozen and n=%d bright plants in real lag-2 successor images; single-stamp scatter exceeds the frozen levels, so the stack ratio is the frozen level verdict'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007 (Kepler-field mosaic, 17 pointings by 8 filters by 4 repeats); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor pool reuses the published lag-1 template-maps target pool (read-only); lag-2/lag-3 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Program 1007 lag-2/lag-3 latent templates: lag-2 Sample-A primary A02 %.0f nJy, lag-3 %.0f nJy (mean stacks)'
reproduce:
  command: 'sh findings/code/%s/run_all.sh'
  files:
%s---

## Evidence

The lag-1 product for this field is `roman-1007-persistence-latent-template-maps` (muse_1007persistencemap): Sample-A primary (saturated AB16-18) mean-stack lag-1 template A02 71.5 +/- 11.5 nJy, bright (saturated AB<16) 142.6 +/- 24.0 nJy, null population (unsaturated AB19-21) -14.1 +/- 22.9 nJy, and Sample-C primary 53.6 +/- 33.8 nJy not detected under its frozen rule. Its RULES state lags 2-4 excluded. The bracket measurement PR1425 (`roman-1007-persistence-latent-measurement`) reports Sample-A saturated AB<15 centre medians of 192, 74, 38, 27 nJy at lags 1-4 (aperture scalars, not maps) and no Sample-C lag>=2 measurement. The deep-field lag-2/lag-3 map product (muse_lag2mapsdeep) covers 1049/1062/1084 only. This entry is the 1007 lag>=2 map product; lag-1 amplitudes are quoted, not re-stamped.

## Measured

- **Pair audit (headers only, frozen before any lag-2/3 stamp).** Each of the 16 Sample-A and 7 Sample-C sequences extends to repeats 2 and 3 of the lag-1 successor visit: same visit, same successor filter and same exposure time as lag 1 for all 46 lag pairs, centre jitter from the lag-1 pointing below 0.1 arcsec, cumulative predecessor shift 222-228 arcsec (Sample A) and about 1353 arcsec (Sample C). Header gaps from predecessor are 3.05-3.37 min (lag 2) and 4.31-4.73 min (lag 3) for Sample A, and 3.37-3.63 / 4.64-5.00 min for Sample C.
- **Sample (frozen).** The predecessor pool is exactly the lag-1 maps pool (3,474 targets: Sample A primary 443, bright 949, nullpop 1,145; Sample C primary 161, bright 359, nullpop 417). Catalogue-only lag-L contamination exclusions (lag 2: intervening lag-1 within 3 px or lag-2 successor within 2.5 px above threshold; lag 3: lags 1-2 within 3 px or lag-3 within 2.5 px) remove 7 rows at lag 2 and 9 at lag 3, leaving %d lag-target rows over %d successor detector-images. For Sample C, whose lag-2/3 successors were never populated before, the identical nearest-source test was computed from the lag-L L4 catalogues in 01_select.py (counts in the audit table). No target was selected on its successor pixels.
- **Stamps and stacks.** Identical to the lag-1 maps: 41 by 41 px Level-2 successor stamps at the integer predecessor pixel, ring-median sky, DQ masking, shifted controls at (+37,-29) and (-29,+41) px in the same image, same validity rules, mean centre-minus-control stack as the frozen headline estimator, median stack and per-target paired median as diagnostics, bootstrap errors (200 resamples, fixed seed). Measured requires at least 15 valid centre stamps; detected requires mean A02 positive and above 3 sigma, control-only A02 within 3 sigma of zero, median-stack and paired-median A02 positive, plus (Sample-A pooled overall primary/bright) a positive symmetric-clean mean A02.
- **Pooled templates by lag (mean stack headline).** %s The mean maps in fig1 show smeared trail pixels from a few successor stamps (the bright and Sample-C mean panels saturate the common colour scale), while the median maps show the small central template; the tabulated mean amplitudes therefore carry their bootstrap errors and median and paired diagnostics alongside.
- **Decay against lag 1 (diagnostic).** Template-median ratios (lag-L median-stack A02 over the published lag-1 median-stack A02) and paired per-target ratios against the lag-1 aperture scalars (restricted to lag-1 paired A02 above 30 nJy) are tabulated in decay_table (in tables.txt): Sample-A primary template-median ratio %.2f at lag 2 and %.2f at lag 3; Sample-C primary %.2f and %.2f. Radial profile of the lag-2 Sample-A primary mean signal (nJy per pixel) is %s. Elapsed time and lag count are confounded at the near-constant cadence; no decay law is fit here.
- **Per-detector, per-filter and per-sequence amplitudes** are tabulated with the same estimators and flags. Sample-A primary detectors pass the frozen rule in %d of %d measured at lag 2 and %d of %d at lag 3. Detector, sequence and filter are partially confounded (rotating blocks of six), so no per-axis correction is recommended.
- **Crowding splits (Sample A, mandatory).** Lag 2 primary: %s. Lag 2 bright: %s. Lag 3 primary: %s. Lag 3 bright: %s.
- **Planted recovery at lag>=2 levels (reported as run).** Empirical stamps scaled to expected A02 10/20/40 nJy (12 per image, %d) plus a bright supplementary set (%d) were planted into three real lag-2 Sample-A successor detector-images. Frozen verdict (stack ratio in 0.80-1.25): stack %.2f, median ratio %.2f, %s. Bright set: median %.2f, stack %.2f, %s. The 1007 lag-1 planted experience (single-stamp scatter 100-200 nJy) is why the stack ratio is the frozen verdict at these levels.

## Inferred

In map form, the 1007 latent at lag 2 and lag 3 is the tabulated per-(lag, batch, sample) template: a central concentration inside about 3 px at the pooled amplitudes above, with the null population showing no central template. For subtracting or flagging latents two and three exposures after a saturated predecessor in this field, the per-lag pooled template is the recommended form, restricted to groups that are measured (and, where a detection is claimed, pass the frozen rule). Nothing is inferred about lag 4, same-pointing repeats, or other programs from these maps.

## Confidence

Confidence rests on the frozen rule as written, applied per (lag, batch, sample) group with the shifted controls, the null population and the planted recovery reported alongside every headline amplitude. Where the frozen planted stack verdict or a group gate fails, the entry says so and the amplitudes are limits, not detections. Sample-A and Sample-C values are never pooled, lags are never pooled, and confounding among detector block, sequence, filter and elapsed time is stated wherever pooled values are quoted.

## Left out

- Lag 1 re-measurement (published templates quoted for decay ratios) and lag 4 (out of frozen scope).
- Same-pointing within-visit predecessor repeats (latent under its own star), excluded as in the lag-1 maps.
- Any pooled A+C or pooled-lag amplitude.
- Predecessor peak-pixel fluence (saturation flag plus kron AB, as in the lag-1 maps and PR1425); sub-pixel structure below integer-centre rounding.
- The full stamp cube (scripts rebuild it from the public bucket); every staged file is named in reproduce.

## Open questions

- Lag-4 template maps on the same predecessors would complete the map-form decay sequence.
- A fluence-normalised lag>=2 template (predecessor Level-2 stamps) would test whether per-detector spread tightens.

## Reproduce

The attached code bundle contains the dated frozen rules (header pair audit, frozen stacking, shifted controls, null population, planted levels), the selection with catalogue-only contamination exclusions, the Level-2 range-read stamp extraction, the per-lag template construction with diagnostics and crowding splits, the decay diagnostics, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. All tables are concatenated in the attached tables.txt; the full per-group radial profiles are rebuilt by 03_templates.py.
""" % (ID,short,claim,ID,ID,ID,ntot,nimg,rows_txt(),
    detcount(2,"A","primary")[0],detcount(2,"A","primary")[1],detcount(3,"A","primary")[0],detcount(3,"A","primary")[1],
    fstack,fmed,("PASS" if fpass else "FAIL"),bmed,bstack,("PASS-order" if bp else "FAIL-order"),len(froz),len(bright),
    ov(2,"A","primary").A02_raw_nJy,ov(3,"A","primary").A02_raw_nJy,ID,repro,ntot,nimg,
    "; ".join(parts),
    float(dec(2,"A","primary","template_median_ratio").ratio_median),float(dec(3,"A","primary","template_median_ratio").ratio_median),
    float(dec(2,"C","primary","template_median_ratio").ratio_median),float(dec(3,"C","primary","template_median_ratio").ratio_median),
    radstr(2,"A","primary"),
    detcount(2,"A","primary")[0],detcount(2,"A","primary")[1],detcount(3,"A","primary")[0],detcount(3,"A","primary")[1],
    crowd_str(2,"primary"),crowd_str(2,"bright"),crowd_str(3,"primary"),crowd_str(3,"bright"),
    len(froz),len(bright),fstack,fmed,("PASS" if fpass else "FAIL"),bmed,bstack,("PASS-order" if bp else "FAIL-order"))
open(D+ID+".md","w").write(entry)
with open(W+"tables.txt","w") as f:
    f.write("### audit.txt (pair audit and selection counts, headers and catalogues only)\n"+AUD+"\n")
    rad=RAD[RAD.level=="overall"]
    det=R[R.level=="det_pooled"]; ovr=R[R.level=="overall"]; crw=R[R.level=="crowd"]
    for name,df in [("templates_table.csv overall groups (both lags; mean stack, median stack, paired median, control stack, bootstrap errors, measured and detected flags)",ovr),
                    ("templates_table.csv per-detector groups (both lags)",det),
                    ("templates_table.csv crowding splits (Sample A, both lags)",crw),
                    ("decay_table.csv (template-median ratios to published lag 1 and paired per-target diagnostics)",DEC),
                    ("radial_table.csv (overall pooled groups only; per-group profiles rebuilt by 03_templates.py)",rad),
                    ("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False,float_format="%.6g")); f.write("\n")
print("entry written",ID,"claim chars",len(claim),"short",short)
