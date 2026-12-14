import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag8maps1007/"; D=ROOT+"/skydex/muse_lag8maps1007/"
os.makedirs(D,exist_ok=True)
ID="roman-1007-persistence-lag-8-template-map"
R=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv")
P=pd.read_csv(W+"planted.csv"); DEC=pd.read_csv(W+"decay_table.csv"); S=json.load(open(W+"summary.json"))
AUD=open(W+"audit.txt").read()
PA=pd.read_csv(W+"pair_audit.csv")
def rng(batch,col,fmt="%.3f"):
    q=PA[PA.batch==batch][col]
    return (fmt%float(q.min()))+"-"+(fmt%float(q.max()))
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
    q=R[(R.level=="det_pooled")&(R.lag==8)&(R.batch==batch)&(R["sample"]==smp)]
    return int(q.detected.sum()),int(q.measured.sum())
def dec(batch,smp,kind):
    q=DEC[(DEC.kind==kind)&(DEC.lag==8)&(DEC.batch==batch)&(DEC["sample"]==smp)]
    return q.iloc[0] if len(q) else None
def decval(batch,smp,kind):
    q=dec(batch,smp,kind)
    return float(q.ratio_median) if q is not None else np.nan
try:
    R1=pd.read_csv(ROOT+"/work/muse_1007persistencemap/templates_table.csv")
    lag1txt="; ".join("Sample %s %s %s"%(b,s,fmt(ov(1,b,s,R1))) for b,s in (("A","primary"),("A","bright"),("A","nullpop"),("C","primary")))
except Exception as e:
    lag1txt="unavailable (%s)"%e
def summtxt(path,prefix,labidx):
    try:
        J=json.load(open(ROOT+path))
        items=[]
        for k,v in J.items():
            if k.startswith(prefix):
                parts=k.split("_")
                items.append("%s %s mean A02 %.0f +/- %.0f nJy (median-stack %.0f, n=%d, detected %s)"%(parts[0],parts[1],v["A02_raw"],v["sigma"],v["A02_median"],v["n"],v["detected"]))
        return "; ".join(sorted(items))
    except Exception as e:
        return "unavailable (%s)"%e
lag23txt=summtxt("/work/muse_lag2maps1007/summary.json","lag","")
lag4txt=summtxt("/work/muse_lag4maps1007/summary.json","lag4_","")
lag5txt=summtxt("/work/muse_lag5maps1007/summary.json","lag5_","")
lag6txt=summtxt("/work/muse_lag6maps1007/summary.json","lag6_","")
lag7txt=summtxt("/work/muse_lag7maps1007/summary.json","lag7_","")
ngtxt=" Across all %d defined groups, %d are measured and %d pass the frozen rule; any passing subgroups are reported unclaimed given the multiple-groups count."%(len(R),int(R.measured.sum()),int(R.detected.sum()))
froz=P[P.kind=="frozen"]; bright=P[P.kind=="bright"]
fmed=float(froz.ratio.median()) if len(froz) else np.nan; fstack=float(froz.measured_A02.mean()/froz.expected_A02.mean()) if len(froz) else np.nan
bmed=float(bright.ratio.median()) if len(bright) else np.nan; bstack=float(bright.measured_A02.mean()/bright.expected_A02.mean()) if len(bright) else np.nan
fpass=bool(np.isfinite(fstack) and 0.80<=fstack<=1.25)
bp=bool(np.isfinite(bmed) and 0.80<=bmed<=1.25)
def crowd_str(smp):
    q=R[(R.level=="crowd")&(R.lag==8)&(R["sample"]==smp)]
    return "; ".join("%s mean %.0f +/- %.0f nJy (median-stack %.0f, paired %.0f, n=%d)"%(r.group,r.A02_raw_nJy,r.A02_raw_sigma,r.A02_median_stack_nJy,r.paired_median_A02_nJy,int(r.n_centre_valid)) for r in q.itertuples())
def radstr(batch,smp):
    q=RAD[(RAD.level=="overall")&(RAD.lag==8)&(RAD.batch==batch)&(RAD["sample"]==smp)].sort_values("rlo")
    return ", ".join("%.1f (%.0f-%.0f px)"%(r.signal_raw,r.rlo,r.rhi) for r in q.itertuples())
parts=[]
for batch,smp,lab in (("A","primary","Sample A primary saturated AB16-18"),("A","bright","Sample A bright saturated AB<16"),("A","nullpop","Sample A null unsaturated AB19-21"),("C","primary","Sample C primary"),("C","bright","Sample C bright"),("C","nullpop","Sample C null")):
    q=ov(8,batch,smp); parts.append("lag8 %s: %s, median-stack A02 %.0f nJy, paired median %.0f nJy, control A02 %.0f nJy"%(lab,fmt(q),q.A02_median_stack_nJy,q.paired_median_A02_nJy,q.A02_ctrl_raw_nJy))
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-8 persistence latent template maps for program 1007, extending the lag-1 maps product (roman-1007-persistence-latent-template-maps), the lag-2/lag-3 maps product (roman-1007-persistence-lag-2-lag-3-template-maps), the lag-4 maps product (roman-1007-persistence-lag-4-template-map), the lag-5 maps product (roman-1007-persistence-lag-5-template-map) and the lag-6 maps product (roman-1007-persistence-lag-6-template-map) and the lag-7 maps product (roman-1007-persistence-lag-7-template-map) on the same Sample A/C predecessor sequences: Sample A 16 same-filter visit jumps and Sample C 7 cross-filter filter-block boundaries, reported separately and never pooled with each other. Lag 8 here is the exposure eight steps after the predecessor in inventory order, repeat 4 of the following visit (the same following visit whose repeat 1 is the lag-5 successor, repeat 2 the lag-6 successor and repeat 3 the lag-7 successor; every visit has only four repeats, so no repeat 8 exists; cumulative predecessor shifts %s arcsec Sample A and about %s arcsec Sample C; lag-8 gaps %s min Sample A and %s min Sample C; same successor filter and exposure time as the lag-1 successor and same visit as the lag-5, lag-6 and lag-7 successors for all 23 pairs). Lags 1-7 are not re-stamped and their published amplitudes are quoted for decay context. "%(rng("A","shift_pred_succ_as","%.0f"),rng("C","shift_pred_succ_as","%.0f"),rng("A","dt_min"),rng("C","dt_min")))
claim=claim+"; ".join(parts)
claim=claim+(". Lag-8 Sample-A primary per-detector groups pass the frozen rule in %d of %d measured detectors. The frozen latent-level planted test (expected A02 10/20/40 nJy, n=%d, levels kept identical to the lag-2/3/4/5/6/7 maps for comparability) gives stack ratio %.2f and median ratio %.2f against the frozen stack band 0.80-1.25 (%s); a supplementary bright planted set gives median ratio %.2f and stack ratio %.2f (%s), as run."%(
detcount("A","primary")[0],detcount("A","primary")[1],len(froz),fstack,fmed,("PASS" if fpass else "FAIL"),bmed,bstack,("PASS-order" if bp else "FAIL-order")))
claim=claim.replace("'","")
short="1007 lag-8 latent template maps: A primary A02 %.0f nJy, null %.0f nJy, limits as tabulated"% (ov(8,"A","primary").A02_raw_nJy, ov(8,"A","nullpop").A02_raw_nJy)
assert len(short)<=120, (len(short),short)
files_code=[("run_all.sh","Commands in the order they were run"),("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
("run_stack.sh","Resume-safe gated launcher for the stamp extraction step (per-image files skipped if present)"),
("RULES.md","Frozen dated rules (2026-12-14) with pair audit, lag-8 geometry alternatives audited and rejected, and scope limits, written before any lag-8 successor pixel stamp was read for this task"),
("00_audit_pairs.py","Header-only lag-8 pair and alternatives audit from the published program 1007 exposure inventory"),
("01_select.py","Target selection reusing the lag-1 maps predecessor pool with frozen catalogue-only lag-8 contamination exclusions (Sample-C lag-1 to lag-4 intervening flags, lag-5, lag-6 and lag-7 intervening flags and lag-8 successor flags for all rows computed from the L4 catalogues by the identical test) and lag-8 crowding covariates"),
("02_stack.py","Level-2 range-read lag-8 successor stamp extraction (centre plus two shifted controls per target)"),
("stamps_lib.py","Frozen 41 by 41 stamp extraction, sky ring and aperture definitions"),
("03_templates.py","Frozen mean-stack lag-8 template maps, median and paired diagnostics, aperture amplitudes, bootstrap errors, crowding splits and detection rule"),
("03d_decay.py","Decay ratios against the published lag-1, lag-3, lag-4, lag-5, lag-6 and lag-7 template amplitudes, and paired per-target diagnostic against the lag-1 aperture scalars"),
("04_planted.py","Planted latent recovery at lag-8 levels (frozen set, stack-ratio verdict) plus supplementary bright set"),
("05_fig.py","Figure script (template maps, per-detector amplitudes, radial profiles)"),
("06_entry.py","Generator of this entry"),
("catread.py","Remote parquet column reader used for the successor catalogues"),
("calio.py","HTTP range reader for Level-2 cal images")]
repro=""
for fn,lab in files_code: repro+="  - path: findings/code/%s/%s\n    label: '%s'\n"%(ID,fn,lab.replace("'",""))
assets=[("fig1_maps.png","Lag-8 template maps: Sample-A pooled primary mean (headline) and median, bright and null-population mean maps, and Sample-C pooled primary mean and median maps, common colour scale"),
("fig2_detectors.png","Per-detector Sample-A lag-8 template amplitudes: normalised primary (top) and raw primary, bright and null A02 (bottom), with bootstrap errors"),
("fig3_radial.png","Pooled radial profiles for the lag-8 template maps"),
("tables.txt","Lag-8 template amplitude tables (overall, per-detector, crowding splits, decay ratios, radial profiles for the pooled groups, planted recovery and the pair audit)")]
for fn,lab in assets: repro+="  - path: findings/assets/%s/%s\n    label: '%s'\n"%(ID,fn,lab)
ntot=int(S["n_targets"]); nimg=int(S["n_images"]); nvalid=int(S["n_centre_valid"])
def rows_txt():
    out=[]
    for batch in ("A","C"):
        lab="Sample A same-filter" if batch=="A" else "Sample C cross-filter"
        q=ov(8,batch,"primary"); qb=ov(8,batch,"bright"); qn=ov(8,batch,"nullpop")
        d=dec(batch,"primary","template_median_ratio")
        out.append("- label: 'Lag 8 %s primary template (saturated AB16-18)'\n  value: '%s'\n  dim: 'Median-stack A02 %.0f nJy, paired %.0f nJy, control %.0f nJy; template-median ratio to lag 1 %.2f (bright %s; null %s)'"%(lab,fmt(q),q.A02_median_stack_nJy,q.paired_median_A02_nJy,q.A02_ctrl_raw_nJy,float(d.ratio_median),fmt(qb).split(",")[0],fmt(qn).split(",")[0]))
    return "\n".join(out)
entry="""---
id: %s
name: 'Program 1007 persistence lag-8 latent template maps'
short_description: '%s'
claim: '%s'
claim_type: measurement
status: candidate
kind: persistence-lag8-template-maps
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/%s/fig2_detectors.png
    label: 'Per-detector lag-8 template amplitudes for Sample A (normalised primary top; raw primary, bright and null-population A02 bottom), with bootstrap errors.'
  - src: findings/assets/%s/fig3_radial.png
    label: 'Pooled radial profiles: Sample-A primary, bright and null signal at lag 8, Sample-C primary signal, and the lag-8 Sample-A control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/%s/fig1_maps.png
  figure_caption: 'Lag-8 latent template maps for program 1007 (centre stack minus shifted-control stack). Top row: Sample-A pooled primary mean (headline), primary median and bright mean maps. Bottom row: Sample-A null-population mean map, Sample-C primary mean map and Sample-C primary median map. Common colour scale in nJy per pixel, set from the lag-8 Sample-A primary centre. The mean maps are dominated off-centre by smeared trail pixels from a few successor stamps while the median maps show no strong central peak.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1007 Kepler-field mosaic lag-8 latent template maps
- 1007 Sample-A separated-pointing lag-8 sequences
- 1007 Sample-C cross-filter boundary lag-8 sequences
summary_rows:
- label: 'Pair audit and searched sample'
  value: 'Samples A (16 sequences) and C (7) extended to lag-8 successors (repeat 4 of the following visit); %d lag-8 target rows, %d successor detector-images, %d valid centre stamps'
  dim: 'Same visit and filter as the lag-5, lag-6 and lag-7 successors and same successor filter/exposure time as lag 1 for all 23 lag-8 pairs, but a new pointing relative to lags 1-4 (header audit); Samples A and C never pooled'
%s
- label: 'Per-detector coverage (Sample A primary)'
  value: 'Lag 8 %d of %d measured detectors pass the frozen rule'
  dim: 'Detector, sequence and filter partially confounded (rotating blocks of six); no hardware correction recommended'
- label: 'Planted recovery at lag-8 levels'
  value: 'Frozen set (10/20/40 nJy expected) stack ratio %.2f, median ratio %.2f, frozen stack band 0.80-1.25 gives %s; bright set median %.2f, stack %.2f (%s)'
  dim: 'n=%d frozen and n=%d bright plants in real lag-8 successor images; single-stamp scatter exceeds the frozen levels, so the stack ratio is the frozen level verdict'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007 (Kepler-field mosaic, 17 pointings by 8 filters by 4 repeats); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor pool reuses the published lag-1 template-maps target pool (read-only); lag-8 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Program 1007 lag-8 latent templates: Sample-A primary A02 %.0f nJy (mean stack)'
reproduce:
  command: 'sh findings/code/%s/run_all.sh'
  files:
%s---

## Evidence

The lag-1 product for this field is `roman-1007-persistence-latent-template-maps` (muse_1007persistencemap), whose RULES state lags 2-4 excluded; its published overall amplitudes read at generation time are: %s. The lag-2/lag-3 product `roman-1007-persistence-lag-2-lag-3-template-maps` (muse_lag2maps1007) excludes lag 4 from its frozen scope; its summary on disk at generation time reads: %s. The lag-4 product `roman-1007-persistence-lag-4-template-map` (muse_lag4maps1007) covers lag 4 only, its summary on disk at generation time reads: %s. The lag-5 product `roman-1007-persistence-lag-5-template-map` (muse_lag5maps1007) covers lag 5 only (repeat 1 of the following visit); its summary on disk at generation time reads: %s. The lag-6 product `roman-1007-persistence-lag-6-template-map` (muse_lag6maps1007) covers lag 6 only (repeat 2 of the following visit) and lists lag 7 as its open question; its summary on disk at generation time reads: %s. The lag-7 product `roman-1007-persistence-lag-7-template-map` (muse_lag7maps1007) covers lag 7 only (repeat 3 of the following visit) and lists lag 8 as its open question; its summary on disk at generation time reads: %s. The bracket measurement PR1425 (`roman-1007-persistence-latent-measurement`) reports Sample-A saturated AB<15 centre medians of 192, 74, 38, 27 nJy at lags 1-4 (aperture scalars, not maps) and no Sample-C lag>=2 measurement. The deep-field lag>=4 map product (muse_lag4mapsdeep, lags 4-9 for 1049/1062/1084) and the other Wave-54 lag-8 siblings (1087 Kepler tile, LMC, 1054 bulge, 1055 M13, 1061, 1043, 1020/1083 ecliptic) cover disjoint programs. This entry is the 1007 lag-8 map product; lags 1-7 amplitudes are quoted, not re-stamped.

## Measured

- **Pair audit (headers only, frozen before any lag-8 stamp).** Program 1007 visits have exactly four repeats (136 visits, repeats 1-4; no repeat 5, 6, 7 or 8 exists), so the lag-8 successor is defined here as the exposure eight steps after the predecessor in inventory order: repeat 4 of the visit following the lag-1 successor visit, the same following visit whose repeat 1 is the lag-5 successor, repeat 2 the lag-6 successor and repeat 3 the lag-7 successor. Alternatives audited and rejected before the freeze: (A1) repeat 8 of a visit - rejected, no exposure has repeat above 4; (A2) repeat 4 of the lag-1 successor visit - rejected, that exposure is pred+4, already the frozen lag-4 successor (pred+8 equals pred+4 for 0 of 23 pairs and shares the lag-1 successor visit for 0 of 23); (A3) the eighth distinct pointing after the predecessor - rejected as a lag-8 definition, because pred+8 shares its pointing with pred+5, pred+6 and pred+7 for all 23 pairs, so a distinct-pointing count would return the lag-5 pointing and would break the inventory-step counting frozen for lags 5, 6 and 7; (A4) pred+8 crossing beyond the following visit - tested and not the case (same visit as pred+5 for 23 of 23 pairs, as pred+6 for 23 of 23 and as pred+7 for 23 of 23). For all 23 pairs (16 Sample A, 7 Sample C) the lag-8 successor has the same visit and filter as the lag-5 successor (centre jitter at most 0.107 arcsec), as the lag-6 successor (jitter at most 0.182 arcsec) and as the lag-7 successor (jitter at most 0.091 arcsec) and the same filter and exposure time as the lag-1 successor, but a new pointing relative to lags 1-4: separation from the lag-1 pointing is 114 arcsec or 499 arcsec (Sample A, by sequence type) and 228 arcsec (Sample C); cumulative separation from the predecessor is %s arcsec (Sample A) and about %s arcsec (Sample C), identical to the lag-5/lag-6/lag-7 shifts within jitter because repeats 1-4 of the following visit share a pointing. Header gaps from predecessor are %s min (Sample A) and %s min (Sample C). This geometry (lags 1-4 share the successor-visit pointing; lags 5-8 share the following-visit pointing) is stated wherever lag-8 amplitudes are compared with lags 1-4; the lag8-vs-lag5, lag8-vs-lag6 and lag8-vs-lag7 comparisons alone share a pointing and differ only in elapsed time.
- **Sample (frozen).** The predecessor pool is exactly the lag-1 maps pool (3,474 targets: Sample A primary 443, bright 949, nullpop 1,145; Sample C primary 161, bright 359, nullpop 417). Catalogue-only lag-8 contamination exclusions (intervening lags 1-7 within 3 px, or the lag-8 successor within 2.5 px above threshold) leave %d lag-8 target rows over %d successor detector-images (%d valid centre stamps). Sample-C intervening flags for lags 1-4 and the lag-5/lag-6/lag-7 intervening and lag-8 successor flags for all rows were computed from the L4 catalogues by the identical nearest-source test in 01_select.py (counts in the audit table). No target was selected on its successor pixels.
- **Stamps and stacks.** Identical to the lag-1/2/3/4/5/6/7 maps: 41 by 41 px Level-2 successor stamps at the integer predecessor pixel, ring-median sky, DQ masking, shifted controls at (+37,-29) and (-29,+41) px in the same image, same validity rules, mean centre-minus-control stack as the frozen headline estimator, median stack and per-target paired median as diagnostics, bootstrap errors (200 resamples, fixed seed). Measured requires at least 15 valid centre stamps; detected requires mean A02 positive and above 3 sigma, control-only A02 within 3 sigma of zero, median-stack and paired-median A02 positive, plus (Sample-A pooled overall primary/bright) a positive symmetric-clean mean A02.
- **Pooled templates at lag 8 (mean stack headline).** %s
- **Decay against lags 1, 3, 4, 5, 6 and 7 (diagnostic).** Template-median ratios (lag-8 median-stack A02 over the published lag-1, lag-3, lag-4, lag-5, lag-6 and lag-7 median-stack A02) and paired per-target ratios against the lag-1 aperture scalars (restricted to lag-1 paired A02 above 30 nJy) are tabulated in decay_table (in tables.txt): Sample-A primary template-median ratio to lag 1 is %.2f (to lag 3 %.2f, to lag 4 %.2f, to lag 5 %.2f, to lag 6 %.2f, to lag 7 %.2f); Sample-C primary %.2f (to lag 3 %.2f, to lag 4 %.2f, to lag 5 %.2f, to lag 6 %.2f, to lag 7 %.2f). Radial profile of the lag-8 Sample-A primary mean signal (nJy per pixel) is %s. Elapsed time, lag count and (from lag 5) successor pointing are confounded except for the shared-pointing lag8-vs-lag5/lag6/lag7 steps; no decay law is fit here.
- **Per-detector, per-filter and per-sequence amplitudes** are tabulated with the same estimators and flags. Sample-A primary detectors pass the frozen rule in %d of %d measured at lag 8.%s Detector, sequence and filter are partially confounded (rotating blocks of six), so no per-axis correction is recommended.
- **Crowding splits (Sample A, mandatory).** Primary: %s. Bright: %s.
- **Planted recovery at lag-8 levels (reported as run).** Empirical stamps scaled to expected A02 10/20/40 nJy (12 per image, %d) plus a bright supplementary set (%d) were planted into three real lag-8 Sample-A successor detector-images. Frozen verdict (stack ratio in 0.80-1.25): stack %.2f, median ratio %.2f, %s. Bright set: median %.2f, stack %.2f, %s. The 1007 lag-1 planted experience (single-stamp scatter 100-200 nJy) is why the stack ratio is the frozen verdict at these levels.

## Inferred

In map form, the 1007 latent at lag 8 (eight separated exposures after the predecessor, repeat 4 of the following visit) is the tabulated per-(batch, sample) template: a central concentration inside about 3 px only where the tabulated group passes the frozen rule, otherwise the tabulated limit. The pooled overall verdicts are those stated in Measured above (%s), with median-stack and paired diagnostics tabulated alongside every mean-stack amplitude, so any central latent eight exposures after a saturated predecessor in this field is bounded by the tabulated amplitudes for its group. For subtracting or flagging latents eight separated exposures after a saturated predecessor in this field, the lag-8 pooled template (or limit, per group) is the recommended form, restricted to groups that are measured (and, where a detection is claimed, pass the frozen rule). Nothing is inferred about lag>=9, same-pointing repeats, or other programs from these maps.

## Confidence

Confidence rests on the frozen rule as written, applied per (batch, sample) group with the shifted controls, the null population and the planted recovery reported alongside every headline amplitude. Where the frozen planted stack verdict or a group gate fails, the entry says so and the amplitudes are limits, not detections. Sample-A and Sample-C values are never pooled, and confounding among detector block, sequence, filter, successor pointing (from lag 5; lags 5-8 share a pointing) and elapsed time is stated wherever pooled values are quoted.

## Left out

- Lag 1-7 re-measurement (published templates quoted for decay ratios) and lag>=9 (out of frozen scope).
- Same-pointing within-visit predecessor repeats (latent under its own star), excluded as in the lag-1 maps.
- Any pooled A+C amplitude.
- Predecessor peak-pixel fluence (saturation flag plus kron AB, as in the lag-1 maps and PR1425); sub-pixel structure below integer-centre rounding.
- The full stamp cube (scripts rebuild it from the public bucket); every staged file is named in reproduce.

## Open questions

- Lag>=9 separated-successor maps do not exist for this field; lag 9 would be repeat 1 of the visit after the following (lag-5/lag-6/lag-7/lag-8) visit.
- A fluence-normalised lag-8 template (predecessor Level-2 stamps) would test whether per-detector spread tightens.

## Reproduce

The attached code bundle contains the dated frozen rules (header pair audit including the lag-8 geometry definition and alternatives A1-A4 audited and rejected, frozen stacking, shifted controls, null population, planted levels), the selection with catalogue-only contamination exclusions, the Level-2 range-read stamp extraction, the lag-8 template construction with diagnostics and crowding splits, the decay diagnostics, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. All tables are concatenated in the attached tables.txt; the full per-group radial profiles are rebuilt by 03_templates.py.
""" % (ID,short,claim,ID,ID,ID,ntot,nimg,nvalid,rows_txt(),
    detcount("A","primary")[0],detcount("A","primary")[1],
    fstack,fmed,("PASS" if fpass else "FAIL"),bmed,bstack,("PASS-order" if bp else "FAIL-order"),len(froz),len(bright),
    ov(8,"A","primary").A02_raw_nJy,ID,repro,
    lag1txt,lag23txt,lag4txt,lag5txt,lag6txt,lag7txt,
    rng("A","shift_pred_succ_as","%.0f"),rng("C","shift_pred_succ_as","%.0f"),rng("A","dt_min"),rng("C","dt_min"),
    ntot,nimg,nvalid,
    "; ".join(parts),
    decval("A","primary","template_median_ratio"),decval("A","primary","template_median_ratio_to_lag3"),decval("A","primary","template_median_ratio_to_lag4"),decval("A","primary","template_median_ratio_to_lag5"),decval("A","primary","template_median_ratio_to_lag6"),decval("A","primary","template_median_ratio_to_lag7"),
    decval("C","primary","template_median_ratio"),decval("C","primary","template_median_ratio_to_lag3"),decval("C","primary","template_median_ratio_to_lag4"),decval("C","primary","template_median_ratio_to_lag5"),decval("C","primary","template_median_ratio_to_lag6"),decval("C","primary","template_median_ratio_to_lag7"),
    radstr("A","primary"),
    detcount("A","primary")[0],detcount("A","primary")[1],ngtxt,
    crowd_str("primary"),crowd_str("bright"),
    len(froz),len(bright),fstack,fmed,("PASS" if fpass else "FAIL"),bmed,bstack,("PASS-order" if bp else "FAIL-order"),
    "; ".join(parts))
open(D+ID+".md","w").write(entry)
with open(W+"tables.txt","w") as f:
    f.write("### audit.txt (pair audit and selection counts, headers and catalogues only)\n"+AUD+"\n")
    rad=RAD[RAD.level=="overall"]
    det=R[R.level=="det_pooled"]; ovr=R[R.level=="overall"]; crw=R[R.level=="crowd"]
    for name,df in [("templates_table.csv overall groups (lag 8; mean stack, median stack, paired median, control stack, bootstrap errors, measured and detected flags)",ovr),
                    ("templates_table.csv per-detector groups (lag 8)",det),
                    ("templates_table.csv crowding splits (Sample A, lag 8)",crw),
                    ("decay_table.csv (template-median ratios to published lag 1, lag 3, lag 4, lag 5, lag 6 and lag 7 and paired per-target diagnostics)",DEC),
                    ("radial_table.csv (overall pooled groups only; per-group profiles rebuilt by 03_templates.py)",rad),
                    ("planted.csv",P)]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False,float_format="%.6g")); f.write("\n")
print("entry written",ID,"claim chars",len(claim),"short",short)
