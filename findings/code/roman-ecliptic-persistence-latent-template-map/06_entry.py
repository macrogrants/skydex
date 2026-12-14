import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_eclipticpersistencemap/"; SK=ROOT+"/skydex/muse_eclipticpersistencemap/"
ID="roman-ecliptic-persistence-latent-template-map"
S=json.load(open(W+"summary.json"))
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv"); PL=pd.read_csv(W+"planted.csv")
SAMP=["S120","S294","S307","S307Q"]
def fmt(v,d=0):
    return "nan" if v is None or (isinstance(v,float) and not np.isfinite(v)) else ("%.*f"%(d,float(v)))
def rad(es,smp,col):
    q=RAD[(RAD.level=="overall")&(RAD.esample==es)&(RAD["sample"]==smp)].sort_values("rlo")
    return "/".join(fmt(v,1) for v in q[col]) if len(q) else "nan"
def ov(es,smp): return S.get(es,{}).get(smp,{})
detected_groups=int(T.detected.sum()); measured_groups=int(T.measured.sum())
det_rows=T[T.detected]
det_txt="; ".join("%s %s (%s/%s): mean A02 %s +/- %s nJy, median %s nJy, paired %s nJy, control %s nJy, n_centre %d"%(r.level,r.group,r.esample,r.sample,fmt(r.A02_mean_nJy),fmt(r.A02_mean_sigma),fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy),fmt(r.A02_ctrl_nJy),int(r.n_centre_valid)) for r in det_rows.itertuples()) if len(det_rows) else "none"
def crowd_txt():
    parts=[]
    for r in T[T.level.str.startswith("crowd_primary")].itertuples():
        sig=fmt(r.A02_mean_sigma)
        sigtxt=(" +/- %s nJy"%sig) if sig!="nan" else " (no bootstrap sigma; unmeasured under the frozen n>=15 rule)"
        parts.append("%s %s: A02 mean %s%s, median %s nJy, paired %s nJy (n_centre %d)"%(r.esample,r.group,fmt(r.A02_mean_nJy),sigtxt,fmt(r.A02_med_nJy),fmt(r.paired_med_A02_nJy),int(r.n_centre_valid)))
    return "; ".join(parts)
frozen_pl=PL[PL.kind=="frozen"] if len(PL) else PL; bright_pl=PL[PL.kind=="bright"] if len(PL) else PL
f_pass = "PASS" if np.isfinite(np.nanmedian(frozen_pl.ratio)) and 0.80<=float(np.nanmedian(frozen_pl.ratio))<=1.25 else "FAIL"
f_diff=float(np.nanmedian(frozen_pl.diff_ratio)) if len(frozen_pl) and "diff_ratio" in frozen_pl else np.nan
b_diff=float(np.nanmedian(bright_pl.diff_ratio)) if len(bright_pl) and "diff_ratio" in bright_pl else np.nan
f_med=float(np.nanmedian(frozen_pl.ratio)) if len(frozen_pl) else np.nan
f_stack=float(frozen_pl.measured_A02.mean()/frozen_pl.expected_A02.mean()) if len(frozen_pl) else np.nan
b_med=float(np.nanmedian(bright_pl.ratio)) if len(bright_pl) else np.nan
b_stack=float(bright_pl.measured_A02.mean()/bright_pl.expected_A02.mean()) if len(bright_pl) else np.nan
per_es=[]
for es in SAMP:
    p=ov(es,"primary"); nu=ov(es,"nullpop")
    per_es.append("%s primary mean A02 %s +/- %s nJy (median %s, paired %s, raw centre median %s, control %s, n=%d, detected=%s); nullpop mean A02 %s +/- %s nJy (median %s, n=%d)"%(
        es,fmt(p.get("A02_mean")),fmt(p.get("sigma")),fmt(p.get("A02_med")),fmt(p.get("paired_med")),fmt(p.get("centre_med")),fmt(p.get("ctrl")),int(p.get("n",0)),p.get("detected"),
        fmt(nu.get("A02_mean")),fmt(nu.get("sigma")),fmt(nu.get("A02_med")),int(nu.get("n",0))))
per_es_txt=" | ".join(per_es)
short="Ecliptic 1020/1083 lag-1 latent template maps per exposure-time class (120/294/307 s), never pooled; stare excluded"
assert len(short)<=120, (len(short),short)
claim=("Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-1 latent template maps for the ecliptic programs 1020 and 1083, per exposure-time class / sample and NEVER pooled across samples (S120 120.17 s strip, S294 294.11 s strip, S307 306.76 s Sep-15 second-of-pair, S307Q 306.76 s Oct stepping quadruples; the two 306.76 s samples are also kept separate), from the separated-step lag-1 pairs of the PR1417 ecliptic bracket sample (%d targets in the three map samples, %d valid centre stamps). Only separated steps are used; the single-pointing 1083 stare (120 exposures, zero separated steps) is excluded and stated as excluded. "
"Per sample, primary (saturated AB 16-18) template: %s. "
"Under the frozen detection rule (%d of %d measured groups pass) a group is a detected positive latent template only if mean, median and paired A02 are positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and (overall per sample) the symmetric-clean mean is positive; groups failing any item are bracketed template limits, not detections. "
"The frozen latent-level planted test (one successor image per sample, 40/80/160 nJy) gives median recovered/expected %.2f (stack %.2f, band 0.80-1.25, verdict %s) and the supplementary bright set %.2f (stack %.2f); differential (planted minus unplanted at the identical pixel) medians are %.2f (frozen) and %.2f (bright), reported as run.")%(
 int(S.get("n_targets",0)), int(S.get("n_centre_valid",0)), per_es_txt, detected_groups, measured_groups, f_med, f_stack, f_pass, b_med, b_stack, f_diff, b_diff)
with open(W+"tables.txt","w") as f:
    # Compact bundle (staging-limit mechanics, amendment in RULES.md): all template
    # groups with their amplitude columns, radial profiles for overall+crowding
    # levels only, rounded; full-precision CSVs are rebuilt by 03_templates.py.
    TT=pd.read_csv(W+"templates_table.csv")
    tcols=["level","group","esample","sample","n_target","n_centre_valid","measured","detected","A02_mean_nJy","A02_mean_sigma","A04_mean_nJy","A02_med_nJy","paired_med_A02_nJy","centre_med_A02_nJy","A02_ctrl_nJy","A02_norm_frac"]
    f.write("### templates_table.csv (compact: all %d groups, amplitude columns, rounded)\n"%len(TT))
    f.write(TT[tcols].round(4).to_csv(index=False)); f.write("\n")
    RR=RAD[RAD.level.isin(["overall"]+[("crowd_primary_%s"%s) for s in SAMP])]
    f.write("### radial_table.csv (compact: overall and crowding levels only, %d of %d rows, rounded)\n"%(len(RR),len(RAD)))
    f.write(RR.round(3).to_csv(index=False)); f.write("\n")
    f.write("### planted.csv\n"); f.write(open(W+"planted.csv").read()); f.write("\n")
    f.write("### targets_all.csv head\n")
    txt="\n".join(open(W+"targets_all.csv").read().splitlines()[:80])+"\n[truncated in bundle; full file rebuilt by 01_select.py]\n"
    f.write(txt); f.write("\n")
    f.write("### summary.json\n"+open(W+"summary.json").read()+"\n")
def q(s): return "'"+str(s).replace("'","''")+"'"
repro_files=[
 ("run_all.sh","Commands in the order they were run","code"),
 ("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)","code"),
 ("RULES.md","Frozen dated rules (2026-12-14), written before any successor pixel stamp was read for this task","code"),
 ("01_select.py","Target selection from the PR1417 ecliptic separated-step lag-1 pairs, plus successor-catalogue crowding covariates; stare excluded","code"),
 ("02_stack.py","Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)","code"),
 ("stamps_lib.py","Frozen 41x41 stamp extraction, clipped-mean source-excluded sky ring and aperture definitions","code"),
 ("03_templates.py","Frozen mean/median template maps per sample (never pooled across samples), aperture amplitudes, bootstrap errors, crowding splits and detection rule","code"),
 ("04_planted.py","Planted latent recovery: frozen latent-level set plus supplementary bright set, one image per sample, with differential diagnostic","code"),
 ("05_fig.py","Figure script (template maps per sample, per-detector amplitudes, crowding splits, radial profiles)","code"),
 ("06_entry.py","Generator of this entry and of the tables bundle","code"),
 ("calio.py","HTTP range reader for Level-2 cal images (copied from the bulge/ecliptic bracket measurements)","code"),
 ("fig1_maps.png","Template maps per sample: primary mean, primary median and nullpop mean","assets"),
 ("fig2_detectors.png","Per-detector primary A02 amplitudes per sample (within sample only)","assets"),
 ("fig2b_crowding.png","Crowding-split (symclean, density) primary A02 points per sample","assets"),
 ("fig3_radial.png","Radial profiles per sample of the template maps","assets"),
 ("tables.txt","All template amplitude, radial, crowding, coverage and planted-recovery tables","assets"),
]
repro="\n".join("  - path: findings/%s/%s/%s\n    label: %s"%(("code" if s=="code" else "assets"),ID,nm,q(lab)) for nm,lab,s in repro_files)
summary_rows=[]
for es in SAMP:
    p=ov(es,"primary"); nu=ov(es,"nullpop"); b=ov(es,"bright")
    summary_rows.append(f"""- label: '{es} primary template (sat AB16-18)'
  value: 'mean A02 {fmt(p.get("A02_mean"))} +/- {fmt(p.get("sigma"))} nJy; median {fmt(p.get("A02_med"))} nJy; paired {fmt(p.get("paired_med"))} nJy; raw centre median {fmt(p.get("centre_med"))} nJy; control {fmt(p.get("ctrl"))} nJy; detected={p.get("detected")}'
  dim: 'n={int(p.get("n",0))} valid centre stamps of {int(p.get("ntarget",0))} targets; normalised {p.get("norm")} +/- {p.get("sigma_norm")}; never pooled across samples'""")
    summary_rows.append(f"""- label: '{es} bright and nullpop'
  value: 'bright sat AB<16 mean A02 {fmt(b.get("A02_mean"))} +/- {fmt(b.get("sigma"))} nJy (median {fmt(b.get("A02_med"))} nJy, n={int(b.get("n",0))}); nullpop unsat AB19-21 mean A02 {fmt(nu.get("A02_mean"))} +/- {fmt(nu.get("sigma"))} nJy (median {fmt(nu.get("A02_med"))} nJy, n={int(nu.get("n",0))})'
  dim: 'Within {es} only; radial primary signal mean (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px): {rad(es,"primary","signal_mean")} nJy/px'""")
summary_rows_txt="\n".join(summary_rows)
entry=f"""---
id: {ID}
name: 'Roman WFI ecliptic (programs 1020 and 1083) lag-1 persistence latent template maps by exposure-time class'
short_description: {q(short)}
claim: {q(claim)}
claim_type: measurement
status: candidate
kind: persistence-latent-template-map
batch_count: {int(S.get("n_targets",0))}
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/fig2_detectors.png
    label: 'Per-detector lag-1 primary template A02 per sample (top panels: S120, S294, S307, S307Q), within sample only, ecliptic 1020/1083. Detector blocks rotate within each sample; see tables.'
  - src: findings/assets/{ID}/fig2b_crowding.png
    label: 'Crowding splits by sample (symmetric-clean versus not, successor density at the sample median): primary mean A02 with bootstrap errors.'
  - src: findings/assets/{ID}/fig3_radial.png
    label: 'Radial profiles per sample of the ecliptic lag-1 template maps (mean stack): primary signal, nullpop signal, and primary control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig1_maps.png
  figure_caption: 'Lag-1 template maps (centre stack minus shifted-control stack), ecliptic 1020/1083, rows are the four exposure-time-class samples (S120 120 s, S294 294 s, S307 306.76 s Sep-15, S307Q 306.76 s Oct stepping, never pooled), columns primary mean, primary median and nullpop mean. Common colour scale in nJy per pixel. The 1083 single-pointing stare is excluded; only separated steps are used.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1020
- Roman WFI program 1083
summary_rows:
{summary_rows_txt}
- label: 'Crowding splits (primary, per sample)'
  value: '{crowd_txt()}'
  dim: 'Symmetric-clean and successor-density splits within each sample; see Measured'
- label: 'Detection counts'
  value: '{detected_groups} of {measured_groups} measured groups pass the frozen detection rule ({det_txt})'
  dim: 'Detection requires mean, median and paired estimators positive, mean over 3 bootstrap sigma, control stack consistent with zero, and (overall per sample) symclean mean positive. Samples/exposure-time classes are never pooled.'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio {f_med:.2f} (stack {f_stack:.2f}, verdict {f_pass}); bright supplementary median {b_med:.2f} (stack {b_stack:.2f}); differential medians {f_diff:.2f} / {b_diff:.2f}'
  dim: 'n={len(frozen_pl)} frozen and n={len(bright_pl)} bright plants, one successor image per sample; frozen band 0.80-1.25'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 (ecliptic field visits and strip) and 1083 (Orion strip; the single-pointing stare is excluded here); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor and successor catalogues are the public Level-4 products via the PR1417 ecliptic bracket measurement target lists and successor catalogue cache (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Ecliptic lag-1 templates per exposure-time class (120/294/307 s), never pooled; 1083 stare excluded'
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
{repro}
---

## Evidence

The PR1417 entry (`roman-ecliptic-persistence-latent-measurement`) publishes forced-aperture brackets for programs 1020 and 1083 at lags 1-3 for samples S120, S294, S307 and S307Q, never pooled across exposure times, and finds saturated lag-1 detections in these sparse fields (for example AB<15 diff-of-medians 174.2 +/- 17.5 nJy in S120, 125.6 +/- 9.9 in S294, 203.0 +/- 11.4 in S307, 121.8 +/- 14.5 in S307Q). The deep-field entry (`roman-wfi-persistence-latent-template-maps-deep-fields`) publishes 2D lag-1 template maps for programs 1049, 1062 and 1084, and the bulge entry publishes the same map product for program 1054. Neither is an ecliptic template map: no stacked 2D predecessor-pixel image, radial profile or per-detector map amplitude exists for 1020/1083. This entry is that map product, built on the PR1417 separated-step lag-1 pairs and targets (read-only, not re-selected on successor pixels) with the deep/bulge stacking method and the bulge frozen sky estimator, kept strictly per sample / exposure-time class. Aperture brackets from PR1417 are quoted for comparison, not refitted; lag 2-3 decay is likewise quoted, not refitted. Only separated steps (pointing shifts over 60 arcsec) are used. The 1083 stare pointing (303.187, -19.973; 120 exposures, zero separated steps) is excluded throughout, as in PR1417.

The main figure shows per-sample primary mean, primary median and null-population mean maps on a common scale; the detector figure shows per-detector primary amplitudes within each sample; the crowding figure shows the symmetric-clean and density splits; the radial figure shows the per-sample profiles. All group amplitudes, including groups below the measurement threshold, are in the tables bundle.

## Measured

- **Sample (frozen 2026-12-14 in the bundled rules, before any successor stamp was read for this task).** Lag 1 only, separated steps only, the 1083 stare excluded: S120 (1020 strip, 120.17 s, shifts 473 arcsec, lag-1 elapsed about 2.9 min), S294 (1083 strip, 294.11 s, shifts 237 arcsec, about 5.5 min), S307 (1020 2026-09-15 A-A-B-B second-of-pair, 306.76 s, successor at pointing B, about 5.5 min), S307Q (1020 Oct stepping quadruples, 306.76 s, about 6 min), targets with the PR1417 frozen lag-1 contamination exclusion. Primary is saturated AB 16-18, bright is saturated AB<16, and the frozen null population is unsaturated AB 19-21. Samples are never pooled with each other, including the two 306.76 s samples. No target was selected on its successor pixels.
- **Stamps and stacks.** 41 by 41 px stamps at the integer predecessor pixel in the Level-2 successor image, sky-subtracted by the iteratively clipped mean of the 16-20.5 px ring excluding DQ, non-finite and catalogue-source pixels (the bulge frozen estimator, adopted in advance here), with identical stamps at (+37,-29) and (-29,+41) px as shifted controls. Mean stack (headline as in the deep/bulge maps), median stack and per-target paired median are all reported; A02 (r<=1.818 px) and A04 (r<=3.636 px) are sums of the template map, bootstrap errors over targets (200 resamples). A group is measured only with at least 15 valid centre stamps; detected only if mean, median and paired A02 are all positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and, for overall per-sample groups, the symmetric-clean mean is positive.
- **Per-sample templates.** {per_es_txt}. Bright per sample: """ + "; ".join("%s mean A02 %s +/- %s nJy (median %s, paired %s, n=%d)"%(es,fmt(ov(es,"bright").get("A02_mean")),fmt(ov(es,"bright").get("sigma")),fmt(ov(es,"bright").get("A02_med")),fmt(ov(es,"bright").get("paired_med")),int(ov(es,"bright").get("n",0))) for es in SAMP) + f""". Radial mean profiles (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px, nJy per pixel, primary): """ + "; ".join("%s %s"%(es,rad(es,"primary","signal_mean")) for es in SAMP) + f"""; nullpop: """ + "; ".join("%s %s"%(es,rad(es,"nullpop","signal_mean")) for es in SAMP) + f""". Normalised primary A02 (fraction of predecessor kron): """ + "; ".join("%s %s +/- %s"%(es,ov(es,"primary").get("norm"),ov(es,"primary").get("sigma_norm")) for es in SAMP) + f""". These per-sample map amplitudes are the 2D form of the PR1417 aperture brackets (AB16-17 and AB17-18 paired medians there are 82.7/33.6 nJy in S120, 99.1/57.6 in S294, 157.8/97.3 in S307, 101.7/63.8 in S307Q); the map adds the spatial template, radial fall-off and per-detector amplitudes within each exposure-time class, and is not pooled across classes.
- **Crowding controls.** {crowd_txt()}. Each split is within one sample; where a split is unmeasured or disagrees with the overall sign, that is stated in the tables and no pooled-across-class value is offered as a substitute. The ecliptic fields are sparse (the reason PR1417 detects latents where the bulge brackets do not), so crowding is a check here, not the expected dominant term.
- **Per-detector, per-filter and per-item coverage.** {measured_groups} groups are measured, {detected_groups} pass the frozen detection rule: {det_txt}. Detector blocks of six rotate within each sample and each item has one filter, so detector, item and filter are partially confounded within a sample; pooled-within-sample per-detector values are reported as measured amplitudes, not hardware corrections, and no correction is recommended. Per-(filter, detector) groups within a sample are listed with counts in the tables; groups below the frozen n>=15 threshold are listed as unmeasured with raw values, not quoted as amplitudes.
- **Planted recovery (reported as run).** Frozen latent-level plants (40/80/160 nJy expected A02, n={len(frozen_pl)}, one successor image per sample) in real successor images: median recovered/expected {f_med:.2f}, stack ratio {f_stack:.2f}, against the frozen band 0.80-1.25 (verdict {f_pass}). Supplementary bright plants (n={len(bright_pl)}): median ratio {b_med:.2f}, stack {b_stack:.2f}. The differential diagnostic (planted minus unplanted A02 at the identical pixel, same extract code) gives frozen-set median ratio {f_diff:.2f} and bright-set {b_diff:.2f}; it isolates the pipeline response from any local background offset and does not change the frozen verdict. Single-stamp ratios at latent level are noise-dominated in individual images, which is why template claims rest on stacks with bootstrap errors and shifted controls, never on single stamps.

## Inferred

Within each exposure-time class separately, the ecliptic template maps give the spatial form of the latents that PR1417 brackets in aperture sums: a central template at the predecessor pixel in the next separated exposure, falling with radius as tabulated, with per-detector amplitudes within a class that can be compared like-for-like only inside that class. The three exposure times (120, 294, 307 s) and the two distinct 306.76 s patterns are reported as separate points and are not combined into one decay or fluence law here; lag- and elapsed-time decay remain the PR1417 bracket result (saturated lag2/lag1 about 0.10-0.31). For catalogue work in these fields, the per-sample templates tabulated here are the appropriate latent-image predictor for separated-step sequences; the 1083 stare, which has no separated step, cannot be corrected from these templates and remains excluded. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated within-sample amplitudes is recommended given the block confounding.

## Confidence

Confidence in the per-sample template measurement is good: three estimators (mean stack, median stack, paired median) and two independent shifted controls are tabulated for every group, the null population was frozen in advance, samples were never pooled, and the one excluded pointing (the 1083 stare) is stated wherever the sample is described. Confidence in any positive latent claim is limited to groups passing every frozen item; the audit trail (rules frozen before any successor stamp was read, planted test reported as run including its frozen band) is in the bundled files. The live Skydex index and live validator are for the coordinator at publish time; the offline validator result is recorded in the working folder.

## Left out

- Lag 2-3 templates (lag-1 map product only; the PR1417 decay brackets are quoted, not refitted).
- The 1083 single-pointing stare and any same-pointing repeat (no separated step; cannot be corrected from these templates).
- Cross-filter pairs and any pooling across exposure-time classes or across the two 306.76 s samples.
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px).
- Per-(filter, detector) maps below the frozen n>=15 threshold (counts listed, amplitudes not quoted).
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures.
"""
open(SK+ID+".md","w").write(entry)
print("wrote",SK+ID+".md","short len",len(short))
print("claim len",len(claim))
