import os, shutil
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_lmcmira")
ID="roman-lmc-mira-long-trend-search-limits"
DEST=os.path.join(ROOT,"skydex/muse_lmcmira",ID); os.makedirs(DEST,exist_ok=True)
par=pd.read_parquet(os.path.join(OUT,"parent.parquet"))
rec=pd.read_csv(os.path.join(OUT,"ogle_recovery.csv"))
inj=pd.read_csv(os.path.join(OUT,"injections.csv"))
def fmt_rec():
    lines=[]
    for r in rec.itertuples():
        lines.append("| %s | %d | %d | %d | %.3f | %.3f |" % (r.group,int(r.ext_n),int(r.match1as_corr),int(r.in_parent),float(r.V1_frac_of_matched),float(r.V1V2_frac_of_matched)))
    return "\n".join(lines)
def fmt_inj():
    lines=[]
    for r in inj.itertuples():
        lines.append("| %g | %.2f | %.3f | %.3f |" % (r.P_d,r.A_semi_mag,r.frac_V1,r.frac_V1V2))
    return "\n".join(lines)
maxd21=float(par.d21.abs().max()); q90=float(par.d21.abs().quantile(.9))
short="Cross-epoch long-trend search in LMC 1018: 0 passers in 55-star parent; saturation/baseline limits"
assert len(short)<=120
entry=f'''---
id: {ID}
name: 'Roman commissioning program 1018 (LMC): cross-epoch long-trend (Mira-like) variable search and its limits'
short_description: '{short}'
claim: 'BASELINE FIRST: the 1018 F146 visit-mean epochs are 12.598 d apart (Date A median MJD 61361.820, 216 exposures over 6.88 h on 2026-11-17; Date B median MJD 61374.417, 648 exposures over 21.21 h on 2026-11-29/30; full span 13.182 d), and with the program-1006 F146 epoch (median MJD 61353.926) the total span is 20.49 d. That is far below Mira and large-amplitude LPV periods (EROS-2 control periods in this footprint: median 340 d, range 109-1201 d), so no period and no Mira classification is possible from these data; the frozen scope is long-trend variables only. A frozen cross-epoch visit-mean search for bright-red (Mira-like colours) stars was applied: of 815,562 stars matched between the two 1018 dates, the unsaturated bright-red parent collapses to 55 stars because essentially every F146<18 star is saturated in the 66 s exposures (saturated fraction >0.2 in 100 per cent of stars at F146 13-17, 99.5 per cent at 17-18, but only 21 per cent at 18-18.5), and the true LPV population (OGLE matched median F146 about 14.8-15.4) is therefore outside the parent. Zero of the 55 parent stars pass the frozen >=0.25 mag corrected cross-epoch trend cut (maximum corrected |D21| = {maxd21:.3f} mag), against 1 of 10,021 blue ensemble controls, 0 of 200 epoch-label permutations, and 1 of 55 displaced pairings. OGLE/EROS/Gaia LPV recovery in the frozen parent is 0 per cent for every control group (all matched controls are saturated); as a diagnostic only, saturated catalogue fluxes flag 3-10 per cent of matched LPVs at the same nominal cut against 0.85 per cent of saturated field stars and 0.13 per cent of RR Lyrae negatives, but PSF-versus-aperture sign agreement on matched LPVs is only 43-54 per cent, so no individual saturated star is claimed. Epoch-mean sinusoid injections show the frozen cut recovers 53 per cent (P=100 d, semi-amplitude 0.5 mag) to 82 per cent (P=100 d, 1.2 mag) of phase-averaged trends in the unsaturated parent, 41-64 per cent at P=200 d and >=0.8 mag, and essentially nothing at P>=400 d. No new long-trend candidate is claimed; there were no passers to pixel-verify.'
claim_type: null-result
status: candidate
kind: lmc-long-trend-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/trend_overview.png
    label: 'Left: corrected cross-epoch delta (E2-E1) against mean 1018 F146 magnitude for the 55-star red/bright unsaturated parent (no star reaches the frozen 0.25 mag cut; maximum |d21| {maxd21:.3f} mag). Right: epoch trends for V1+V2 passers - none exists, so the panel is empty by construction.'
  - src: findings/assets/{ID}/injection_recovery.png
    label: 'Epoch-mean-level sinusoid injections into the 55-star parent: fraction passing the frozen V1+V2 cuts against semi-amplitude, by period. Recovery requires a >=0.25 mag change over the 12.598 d separation, so P>=400 d trends are almost never recovered.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/trend_overview.png
  figure_caption: 'Parent-sample cross-epoch trends in LMC 1018: no star reaches the frozen 0.25 mag cut (maximum corrected |d21| {maxd21:.3f} mag among 55 stars).'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: 'Baseline (prominent)'
  value: '1018 A->B median separation 12.598 d (full span 13.182 d); 1006 F146 to 1018B 20.49 d'
  dim: 'A: 216 F146 exposures, MJD 61361.676-61361.963 (2026-11-17), median 61361.820; B: 648 exposures, MJD 61373.975-61374.858 (2026-11-29/30), median 61374.417; 1006 F146 median MJD 61353.926. Far below LPV periods (control median 340 d): long-trend only, no periods'
- label: Parent searched (frozen)
  value: '55 red bright unsaturated stars (of 815,562 cross-date matches; 12,689 bright+valid before the red cut)'
  dim: 'Common positional matches (mutual nearest <=0.5 arcsec), nvalid and saturated-fraction cuts, mean 1018 F146 17.67-18.49 (median 18.35), colours F106-F158>=0.30 and F129-F158>=0.12 from program 1006; all 55 have a 1006 F146 epoch'
- label: Frozen passers (real vs controls)
  value: 'Parent V1 0/55, V1+V2 0/55; blue control 1/10,021; epoch-label permutations 0 (median and max over 200); displaced pairing 1/55'
  dim: 'Corrected |D21|>=0.25 mag and >=6 ensemble sigma, aperture delta same sign and >=50 per cent; V2 adds a same-sign >=0.20 mag 1006-to-1018B trend'
- label: OGLE LPV recovery (frozen parent)
  value: '0 per cent in every group (Mira, SRV, OSARG, Gaia LPV); saturated diagnostic flags 3-10 per cent (see Evidence)'
  dim: 'Matched LPVs are saturated: OGLE3 Mira 0/52 in parent, SRV 0/322, OSARG-AGB 0/1345, Gaia LPV 0/1052 after catalogue offset correction; RR Lyrae negative control also 0 in parent by colour/brightness'
- label: Injection recovery (epoch-mean sinusoids)
  value: 'P=100 d: 2/53/72/78 per cent at A=0.3/0.5/0.8/1.2 mag; P=200 d: 0/0.3/41/64 per cent; P=400 d: <=2 per cent; P=800 d: 0 per cent'
  dim: '2000 seeded trials per (P,A) cell injected into parent epoch means and passed through the frozen V1+V2 cuts; phase-averaged'
- label: Pixel verification
  value: 'Not applicable: 0 frozen passers'
  dim: 'Frozen pixel rules (centred star in both epochs, no brighter neighbour within 1.5 arcsec, unsaturated core, same-sign pixel delta) had no target; saturated-wing pixel photometry for the LPV population was not performed and no saturated star is claimed'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Epoch fluxes are median Level-4 catalogue fluxes from the earlier LMC search products in this repository, used read-only; colours and the 1006 F146 epoch are from the earlier LMC-variable products, used read-only.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No claim: 0 passers in a 55-star unsaturated parent; true Miras are saturated and the 12.6 d baseline cannot measure periods'
  plot:
    mode: line
    x_label: Injected semi-amplitude (mag)
    y_label: Fraction recovered (V1+V2)
    y_ref: 0.5
    series:
    - label: 'P=100 d injections'
      color: '#257de0'
      points:
      - [0.3, 0.019, 0.0]
      - [0.5, 0.529, 0.0]
      - [0.8, 0.720, 0.0]
      - [1.2, 0.784, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the epoch means, selection, controls, injections and this entry from the read-only earlier LMC and LMC-variable products.'
  data_inputs: 'Read-only Level-4 epoch matrices and reference catalogues (work/lmc/lc), read-only program-1006 colours (work/lmcvar/colors.parquet), and the on-disk OGLE/EROS/Gaia control table (work/lmcvar/ext/ext_all.parquet)'
---

## Evidence

Baseline and cadence were audited before any variability statistic was computed (01_audit.py): program 1018 Date A has 216 F146 exposures from MJD 61361.67639 to 61361.96321 on 2026-11-17 (span 6.88 h, median cadence 113.7 s, median MJD 61361.81953); Date B has 648 exposures from MJD 61373.97453 to 61374.85810 on 2026-11-29/30 (span 21.21 h, median cadence 116.8 s, median MJD 61374.41738). The median-to-median separation is 12.598 d and the full span is 13.182 d. The program-1006 F146 visit used for colours and for the earliest epoch has 49 exposures at MJD 61353.8958-61353.9569 on 2026-11-09 (median 61353.9264); the harvested colour product uses three dithers per star per filter. Rules were frozen in a dated file on 2026-12-12 before any survivor was listed (aggregate cadence and control-group colour quantiles only). Two dated amendments are recorded in the attached rules: A1 after a control aggregate showed that the per-date reference sid is a row index and not a cross-date identifier (same-sid separations of 228-402 arcsec), which invalidated the first sid-based join and its provisional output (discarded uninspected); the join is positional (mutual nearest neighbours within 0.5 arcsec, matched separations median 0.015 arcsec, 815,562 of 1,861,129 date-B reference stars matched). A2 records the saturation interpretation. This search is distinct from the published LMC short-period variable catalogue (within-visit periods of 4 min to 8.5 h; slower variables were explicitly set aside there) and from the within-visit white-dwarf variability search: here only visit-mean magnitudes are compared across epochs. Saturation dominates the bright end: the fraction of stars with saturated fraction <=0.2 in both epochs is 0.000 at mean F146 13-17, 0.003 at 17-18, 0.789 at 18-18.5 and 0.978 at 18.5-19, so the frozen unsaturated bright-red parent (mean F146 <=18.5, F106-F158 >=0.30, F129-F158 >=0.12, both-epoch validity cuts) contains 55 stars (mean F146 17.67-18.49, median 18.35; 35 with nearest neighbour >=0.8 arcsec). Pooled parent ensemble: median D21 offset +0.021 mag, MAD sigma 0.0071 mag (per-detector cells are tabulated in the attached tables; most cells fall back to the pooled parent values because the parent is so small). The largest corrected |D21| in the parent is {maxd21:.3f} mag (90th percentile {q90:.3f} mag), below the frozen 0.25 mag cut.

## Measured

- **Frozen selection.** Cut flow: 815,562 cross-date positional matches; 692,990 after validity/saturation cuts; 12,689 after the bright cut (mean 1018 F146 <=18.5, each epoch <=19.5); 55 after the red cut. Zero parent stars pass V1 (corrected |D21| >=0.25 mag, >=6 ensemble sigma, 0.2-arcsec aperture delta same sign and at least half the PSF delta) and zero pass V1+V2 (adding a same-sign >=0.20 mag corrected 1006-to-1018B trend; all 55 parent stars have a 1006 F146 measurement). Controls at the same cuts: blue ensemble control (same validity/bright cuts, F106-F158 <0.10) 1 passer in 10,021 for both V1 and V1+V2; epoch-label permutations of the three epochs (200 seeded permutations of the parent) give median 0 and maximum 0 V1 passers; displaced pairing (each star paired with a rolled epoch mean from another star in the same detector/magnitude cell) gives 1 of 55. There is no excess of long-trend passers in the red parent over any control, and no passer exists to pixel-verify or to check against Skydex or the Transient Name Server.
- **OGLE/EROS/Gaia LPV recovery (positive control, frozen parent).** After per-catalogue median offset correction (offsets <=0.16 arcsec), matched-at-1-arcsec controls in the frozen parent are zero for every group, because the matched LPVs are saturated (OGLE3 Mira 52 matched, 0 in parent; EROS2 Mira 45 matched, 0 in parent; OGLE3 SRV 322 matched, 0; OGLE3 OSARG-AGB 1345 matched, 0; Gaia LPV 1052 matched, 0). The OGLE4 RR Lyrae negative control (780 matched) is likewise 0 in parent, excluded by brightness/colour as designed. The V1 columns below are the saturated diagnostic defined next, NOT frozen-parent recovery:

| group | ext rows | matched 1as (corr) | in parent | nominal V1 frac | nominal V1+V2 frac |
|---|---|---|---|---|---|
{fmt_rec()}

- **Saturated diagnostic tier (not a claim).** Applying the same nominal delta/aperture cuts to saturated rows with the unsaturated ensemble sigma is not statistically valid (Amendment A2), but as a diagnostic the flag rate is 9.6 per cent for OGLE3 Mira matched stars (5/52), 4.4 per cent for EROS2 Mira (2/45), 4.3 per cent for OGLE3 SRV, 3.4/2.6 per cent for OGLE3 OSARG-AGB/RGB, 4.4 per cent for Gaia LPV and 4.1 per cent for VSX M/SR, against 0.85 per cent (195/22,976) for saturated field stars at mean F146 <18.5 and 0.13 per cent (1/780) for the RR Lyrae negative control. The excess shows saturated catalogue fluxes do move for many true LPVs over 12.6 d, but the per-star fluxes are unreliable: among all matched saturated LPV controls the PSF and aperture D21 signs agree for only 43-54 per cent, saturated field stars at F146 13-17 show |D21| >=0.25 mag in 3.8-8.9 per cent of cases from flux failures alone, and 90 per cent or more of each true LPV group is not flagged. No saturated star is named as a candidate and no saturated flag is counted as a recovery in the frozen sense; wing pixel photometry excluding saturated cores would be needed to validate any individual object, and was not performed.
- **Injections.** Sinusoids in magnitudes were added to the parent epoch means (E0/E1/E2 at their median MJDs), 2000 seeded trials per (period, semi-amplitude) cell, and passed through the frozen V1+V2 cuts with frozen ensemble sigmas. Recovery (V1+V2): P=100 d: 1.9, 52.9, 72.0, 78.4 per cent at semi-amplitudes 0.3, 0.5, 0.8, 1.2 mag; P=200 d: 0, 0.3, 40.6, 63.6 per cent; P=400 d: 0, 0, 0, 2.2 per cent; P=800 d: 0 per cent at all amplitudes. This is an epoch-mean-level sensitivity only (no pixel or raw-flux injection).

| P (d) | A semi (mag) | V1 frac | V1+V2 frac |
|---|---|---|---|
{fmt_inj()}

## Inferred

The defensible limit is narrow and tier-specific. For unsaturated bright-red stars at mean F146 17.7-18.5 in this field, there is no star whose visit-mean magnitude changed by >=0.25 mag (corrected) between 2026-11-17 and 2026-11-29/30 with a consistent aperture delta, and the injection grid shows such a change would have been recovered for short-period (100-200 d) large-amplitude trends at the rates tabulated. The search says essentially nothing about true Miras: their mean F146 magnitudes (about 14.8-15.4 for matched OGLE controls) place them in the saturated regime where Level-4 PSF and small-aperture fluxes have heavy-tailed epoch-to-epoch failures (3.8-8.9 per cent of saturated field stars show spurious >=0.25 mag epoch deltas), and the 20.49 d total span covers at most a fifth of even a 100 d cycle and typically <5 per cent of a Mira cycle. A null result here must not be read as a limit on Mira occurrence, amplitudes or periods in the LMC; it is a limit on catalogue-flux long-trend detection in the unsaturated window of program 1018. The one blue-control passer (1/10,021) and the one displaced-pairing passer (1/55) are control counts only; neither is a candidate and neither was pixel-checked, because neither belongs to the frozen red parent.

## Confidence

High confidence in the zero-passer verdict for the frozen parent: it is a direct count (maximum parent |corrected D21| {maxd21:.3f} mag against a 0.25 mag cut), corroborated by permutation (0/200), displaced (1/55) and blue-control (1/10,021) counts. Confidence in the saturation explanation is high: it is measured directly (saturated fractions by magnitude, 0 matched LPVs in parent across five independent control catalogues, and PSF/aperture sign agreement near chance on saturated LPV controls). Confidence in the injection fractions is moderate: they are epoch-mean-level injections into a 55-star parent (resampled with replacement), so they measure the frozen cut phase-averaged trend sensitivity, not pixel-level completeness for blended or saturated stars, for which no efficiency is claimed.

## Left out

- Saturated LPVs (the main Mira population in this field): no candidate is claimed from saturated catalogue fluxes, and no wing pixel photometry was performed. The saturated diagnostic flag rates are group statistics only; individual flagged saturated stars are not listed as candidates.
- Periods and light-curve shapes: impossible at a 12.598 d (1018 only) / 20.49 d (with 1006) baseline against 100-1201 d control periods. No periodogram was run and no period is quoted.
- Stars failing the frozen bright cut (mean F146 >18.5), including the 461 unsaturated red stars at 18.5-20 (maximum corrected |D21| 0.196 mag, also zero passers at the frozen cut, reported here as an aggregate only) and fainter unsaturated stars in general: outside the frozen Mira-like bright selection, not searched for candidates.
- Stars without a cross-date positional match (1,045,567 date-B reference stars): no date-A epoch mean exists in the copied products for them; they are not in any denominator.
- Skydex index, Transient Name Server and SIMBAD checks: not run on any candidate, because the frozen parent produced no candidate. The OGLE/EROS/Gaia/VSX control matches above are the known-object check for this null result.
- Pixel verification: no frozen passer existed to verify. The frozen pixel rules are recorded in the attached rules; the latent-image test applies to single-date claims, and no claim here rests on a single date.

## Open questions

- Can wing pixel photometry (PSF wings excluding saturated cores) recover epoch-mean fluxes for the saturated LPV population in programs 1018/1006 well enough to search the same 12.6-20.5 d trend, and would the OGLE diagnostic excess (3-10 per cent flagged vs 0.85 per cent saturated-field baseline) then become individual recoveries?
- What is the saturation threshold in F146 for the 66 s exposures as a function of sub-pixel position, and can a per-star saturation correction calibrated on OGLE LPVs reduce the 3.8-8.9 per cent spurious-delta rate among saturated field stars?
- Would a third 1018-like epoch months later (a real Mira phase baseline) turn the saturated diagnostic into a controlled recovery test, given that even perfect epoch fluxes over 20 d cannot measure a Mira period?

## Reproduce

The attached code bundle contains the dated frozen rules with Amendments A1-A2, the cadence audit, the control-group aggregate definitions, per-date epoch-mean builders and the positional join, the saturation diagnostic, the frozen selection with permutation/displaced/blue controls and OGLE recovery, epoch-mean injections, the (empty) pixel-verification step, figures, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle.
'''
open(os.path.join(DEST,ID+".md"),"w").write(entry)
for f in ["trend_overview.png","injection_recovery.png"]:
    shutil.copy(os.path.join(OUT,"fig",f),os.path.join(DEST,f))
tab=[]
def sec(name,path):
    tab.append("### "+name)
    try: tab.append(open(path).read())
    except Exception as e: tab.append("MISSING %s %r"%(path,e))
sec("ensemble_stats.csv",os.path.join(OUT,"ensemble_stats.csv"))
sec("ogle_recovery.csv",os.path.join(OUT,"ogle_recovery.csv"))
sec("injections.csv",os.path.join(OUT,"injections.csv"))
sec("diag2.log",os.path.join(OUT,"diag2.log"))
sec("02b_sat_diag2.log",os.path.join(OUT,"02b_sat_diag2.log"))
sec("03_select3.log",os.path.join(OUT,"03_select3.log"))
pcols=["det","sid","ra","dec","magE0","magE1","magE2","mean1018","c106_158","c129_158","d21","d20","S21","nn"]
tab.append("### parent_55.csv"); tab.append(par[pcols].to_csv(index=False))
tab.append("### pixel_results.csv (0 passers)"); tab.append(open(os.path.join(OUT,"pixel_results.csv")).read())
tab.append("### audit.txt"); tab.append(open(os.path.join(OUT,"audit.txt")).read())
open(os.path.join(DEST,"tables.txt"),"w").write("\n".join(tab)+"\n")
print("entry written",ID,"parent",len(par),"maxd21",maxd21)
