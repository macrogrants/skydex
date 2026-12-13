import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Entry generator for muse_cephvar18. Reads 01_measure outputs only.
import pandas as pd, numpy as np, shutil
ROOT="the project root"; W=f"{ROOT}/work/muse_cephvar18"
ID="roman-program-1018-known-cepheid-two-epoch-variability-measurement"
S=f"{ROOT}/skydex/muse_cephvar18/{ID}"; os.makedirs(S,exist_ok=True)
u=pd.read_csv(f"{W}/matched_CEPALL_PLUS.csv"); rr=pd.read_csv(f"{W}/matched_RRall.csv")
st=pd.read_csv(f"{W}/tier_stats.csv"); bn=pd.read_csv(f"{W}/binned.csv")
pm=pd.read_csv(f"{W}/perm_control.csv"); fn=pd.read_csv(f"{W}/field_noise.csv")
def get(sample,tier,pred,obs):
    s=st[(st["sample"]==sample)&(st.tier==tier)&(st.pred==pred)&(st.obs==obs)]
    return s.iloc[0].to_dict()
sat=get("CEPALL_PLUS","SAT","pred_exp","dD21_psf"); satap=get("CEPALL_PLUS","SAT","pred_exp","dD21ap")
satmed=get("CEPALL_PLUS","SAT","pred_med","dD21_psf")
rrh=get("RRall","HEADLINE","pred_exp","dD21_psf"); rrhmed=get("RRall","HEADLINE","pred_med","dD21_psf")
hl=u[u.tier=="HEADLINE"].sort_values("P")
n_hl=len(hl); n_sat=int((u.tier=="SAT").sum()); n_part=int((u.tier=="PARTIAL").sum())
hl_lines=[]
for _,r in hl.iterrows():
    hl_lines.append(f"  {r['name']} mode {r['mode']} P={r.P:.4f} d, A_I={r.AI:.3f}: "
      f"pred(exp-avg)={r.pred_exp:+.3f}, pred(median-MJD)={r.pred_med:+.3f}, observed D21={r.dD21:+.3f} (ap02 {r.dD21ap:+.3f}), "
      f"magE1={r.magE1:.3f} magE2={r.magE2:.3f}, sat=({r.sat1:.3f},{r.sat2:.3f}), mean1018={r.mean1018:.3f}, c106_158={r.c106_158:+.3f}")
hl_block="\n".join(hl_lines)
def binline(sample,tier,kind,binv):
    b=bn[(bn["sample"]==sample)&(bn.tier==tier)&(bn.kind==kind)&(bn.bin==binv)]
    if not len(b): return "  (none)"
    r=b.iloc[0]; return f"  {binv}: n={int(r.n)} med|dD21|={r.med_abs_dD21:.3f} rms={r.rms_dD21:.3f} med|pred|={r.med_abs_pred:.3f}"
short="1018 known Cepheids: two-epoch Dmag vs OGLE phase; unsaturated n=2, saturated slope 0.35+/-0.15"
assert len(short)<=120, len(short)
md=f"""---
id: {ID}
name: "Roman program 1018: known LMC Cepheid two-epoch variability amplitude vs OGLE phase (measurement/limits)"
short_description: "{short}"
claim: "For OGLE/VMC Cepheids matched in the Roman program 1018 footprint, the observed epoch-B-minus-A F146 delta-magnitude (median separation 12.597 d) was compared with the delta predicted from published OGLE periods, times of maximum and I-band amplitudes (sinusoid predictions, exposure-averaged over the actual 1018 exposure times as primary; epoch-median-MJD predictions secondary), under rules frozen on 2026-12-13 before any Cepheid delta-magnitude was computed. Of 4658 catalogue Cepheids (classical F/1O, Type II, anomalous), 110 match at 1 arcsec (offset-corrected) to the 1018 epoch product and 48 are common-valid (at least 150 epoch-A and 450 epoch-B exposures); only 2 of the 48 are unsaturated in both epochs (saturated fraction at most 0.2 each), so the headline unsaturated measurement is a two-star limit, not a population slope. The two headline stars are consistent with their exposure-averaged predictions (a P=0.319 d first-overtone star predicted near zero by within-epoch smearing and observed at +0.001 mag; a P=1.209 d Type II star predicted +0.170 and observed +0.085). The saturated diagnostic tier (46 common-valid Cepheids) retains phase signal in catalogue PSF fluxes: observed-vs-predicted slope k=0.354+/-0.150 (bootstrap), Pearson r=0.504, sign agreement 13/22 for |pred|>0.10, above all 1000 random-phase permutations, with median |observed delta| rising monotonically across predicted-amplitude bins; aperture (ap02) deltas for the same saturated stars carry no signal (r=0.048, RMS 0.70 mag). RR Lyrae negative controls (367 unsaturated) show near-zero slope as expected under within-epoch smearing/scatter. No new Cepheid candidates are claimed; this is a known-population recovery/limits measurement, distinct from the PR1016 CMD census (no periods or variability) and from the lmcmira long-trend search."
claim_type: null-result
status: candidate
kind: lmc-cepheid-two-epoch-variability-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/{ID}/obs_vs_pred.png
  figure_caption: "Observed epoch B-A F146 delta-mag (field-offset corrected, PSF) vs OGLE-ephemeris exposure-averaged prediction for matched known Cepheids. Filled points: saturated diagnostic tier (n=46), coloured by OGLE mode; orange stars: the 2 both-epoch-unsaturated headline Cepheids. Dashed: 1:1 (I-band scale); solid: fitted slope k=0.35."
  cutouts:
  - src: findings/assets/{ID}/binned_controls.png
    label: "Left: median |observed delta| in frozen |predicted| bins for the saturated Cepheid tier and the RR Lyrae unsaturated control. Right: VMC Cepheids, T0-free test (median |observed delta| vs |sin(pi delta-phase)| bins, saturated tier)."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- OGLE-IV LMC classical/Type II/anomalous Cepheid catalogues (positions, periods, Tmax, A_I)
- VMC LMC Cepheid catalogue (Ripepi et al. 2022, on-disk VizieR table)
summary_rows:
- label: "Epochs and cadence"
  value: "1018 epoch A 2026-11-17 (217 exposures listed, median MJD 61361.82019) and epoch B 2026-11-29/30 (648 exposures, median MJD 61374.41738); median separation 12.597 d; epoch spans 0.287 d and 0.884 d"
  dim: "All F146; epoch medians are lmcmira positional joins (mutual NN at most 0.5 arcsec), read-only"
- label: "Matched known Cepheids"
  value: "110 of 4658 OGLE Cepheids matched at 1 arcsec offset-corrected (median sep 0.06 arcsec); 48 common-valid: 2 HEADLINE unsaturated, 46 saturated diagnostic, 62 matched-but-partial (counts only)"
  dim: "CEP_F 57, CEP_1O 41, T2CEP 10, ACEP_all 2 matched; per-group tiers in tables"
- label: "Headline unsaturated (n=2)"
  value: "{n_hl} stars (listed in Measured); no population slope is claimed at this size"
  dim: "Both-epoch sat<=0.2, n1>=150, n2>=450, finite mags (frozen)"
- label: "Saturated diagnostic tier (n=46, PSF)"
  value: "slope k={sat['k_origin']:.3f}+/-{sat['k_bootse']:.3f}, r={sat['pearson_r']:.3f}, Spearman {sat['spearman_rho']:.3f}, sign agreement {sat['sign_agree_abspred_gt0p10']:.2f} ({int(sat['n_sign'])} with |pred|>0.10); RMS obs {sat['rms_obs']:.3f}, RMS resid {sat['rms_resid']:.3f} mag"
  dim: "Diagnostic only: saturation corrupts per-star fluxes; k is an I-to-F146 scale on saturated PSF photometry, not a clean amplitude ratio"
- label: "Saturated tier (ap02 cross-check)"
  value: "k={satap['k_origin']:.3f}+/-{satap['k_bootse']:.3f}, r={satap['pearson_r']:.3f}, RMS obs {satap['rms_obs']:.3f} mag: aperture deltas carry no usable signal for saturated stars"
  dim: "Same stars, ap02 epoch medians, own field offsets"
- label: "RR Lyrae negative control (n=367 unsaturated)"
  value: "exposure-averaged slope k={rrh['k_origin']:.3f}+/-{rrh['k_bootse']:.3f}, r={rrh['pearson_r']:.3f}; median-MJD slope k={rrhmed['k_origin']:.3f}, r={rrhmed['pearson_r']:.3f}; RMS pred 0.136/0.243 vs RMS obs 0.072"
  dim: "Short-period (0.2-0.98 d) true variables: within-epoch phase coverage smears epoch medians; pipeline returns ~no slope, while |delta| scatter exceeds field noise"
- label: "Field noise floor"
  value: "Both-unsaturated common-valid field stars: epoch offset +0.014 to +0.019 mag (subtracted per mag bin), MAD-sigma 0.011 (mean1018 18-20) to 0.027 (22-24) mag"
  dim: "Computed from field stars only, frozen bins; saturated-tier residuals (0.097 mag) are ~5-9x this floor"
- label: "VMC T0-free corroboration"
  value: "233 parsed VMC Cepheids, 99 matched raw 1 arcsec at periods on disk, 0 headline / 39 saturated common-valid; Spearman(|dD21|, AmpKs*|sin(pi dphi)|)=0.80 (p=1.5e-9)"
  dim: "VMC table has no Tmax on disk (checked); test uses period only; sample overlaps the bright OGLE population, so it corroborates rather than adds independent stars"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 (with program 1006 colours descriptive only); data processed and served by the Roman Science Operations Center at STScI (MAST). Epoch photometry is from the lmcmira positional-join product in this repository, used read-only; OGLE and VMC catalogues are public external tables used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1018; OGLE-IV LMC Cepheid catalogues; VMC LMC Cepheid catalogue
  release: First public commissioning release (bucket listing of 2026-12-09); OGLE files on disk downloaded 2026-12-11
viewer_data:
  export_pill: "Measurement/limits: known-Cepheid two-epoch deltas vs OGLE phase; unsaturated n=2, saturated tier diagnostic; no new candidates"
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order: step-zero audit, dated frozen rules (with Amendment A1), this measurement with permutation/RR/VMC controls, figures, and this entry generator, all from read-only earlier products."
  data_inputs: "Read-only lmcmira epochs_all epoch medians (magE1/magE2, ap02, saturation fractions, 1006 colours), read-only OGLE4 Cepheid and RR Lyrae catalogue files (ident positions; dat P, Perr, Tmax, A_I), read-only VMC Cepheid VizieR table, and the 1018 exposure index (mjd_mid lists)."
---

## Evidence

Program 1018 took 865 F146 exposures in two clusters: epoch A on 2026-11-17 (217 listed exposures, median MJD 61361.82019, span 0.287 d) and epoch B on 2026-11-29/30 (648 exposures, median MJD 61374.41738, span 0.884 d), median separation 12.597 d. That cadence cannot determine Cepheid periods, and this entry claims none: it uses PUBLISHED OGLE periods, times of maximum brightness (Tmax, HJD-2450000) and I-band amplitudes (A_I, max-min) from the on-disk OGLE-IV LMC Cepheid catalogues, and asks only whether the two Roman epoch medians differ by the amount those ephemerides predict. The primary prediction is a sinusoid m(t)=Imean-(A_I/2)cos(2pi*phi) averaged in flux over the actual exposure mjd_mid lists of each epoch (median flux converted back to mag), which folds in within-epoch phase smearing for short-period stars; the secondary prediction evaluates the same sinusoid at the epoch median MJDs. Harmonic shape terms (R21/phi21/R31/phi31) are not used, so F-mode shape error of order 0.1 mag is expected and stated. Epoch photometry is the lmcmira positional join (per-detector mutual nearest neighbours within 0.5 arcsec; sid is the date-B key and is never joined across dates), read-only. A per-mag-bin field median D21 offset (+0.014 to +0.019 mag) was subtracted using field stars only.

Saturation decides what can be a headline measurement. In the common-valid sample (n1 at least 150, n2 at least 450), the both-epoch unsaturated fraction is 0.000 below mean F146 17.5 and 0.804 at 18.0-18.5 (lmcrgb/lmcmira audits, read-only), and the matched OGLE Cepheids sit at mean1018 about 14.6-19.3. Frozen rules (2026-12-13, before any Cepheid delta was computed; step-zero saw only match/saturation counts, catalogue distributions, predicted terms and field noise) require sat1<=0.2 and sat2<=0.2 in BOTH epochs for the headline tier. Only 2 of 48 common-valid matched Cepheids pass. The saturated tier is therefore reported separately as a diagnostic, exactly as the brief and the lmcmira Amendment A2 require. This entry is distinct from PR1016 (muse_lmcceph CMD census: catalogue periods withheld, no variability measured), from lmcmira (bright-red long-trend parents, no Cepheid phase test), from lmcrrlyr (RR Lyrae period search; here RR Lyrae are a control sample), and from muse_bulgeceph (program 1054 bulge field).

## Measured

- **Match and tiers (frozen).** 4658 OGLE Cepheids (F 2439, 1O 1780, T2CEP 291, ACEP 148): 110 matched at 1 arcsec offset-corrected (per-catalogue offsets about -0.08,+0.05 arcsec; median separation 0.06 arcsec, max 0.40). Tiers: HEADLINE 2, SAT 46, PARTIAL 62 (matched but not common-valid; counts only, no statistics).
- **Headline unsaturated stars (the entire reliable sample).**
{hl_block}
  The P=0.319 d star is predicted at +0.103 by the median-MJD sinusoid but only +0.014 after exposure averaging (epoch B spans 2.8 cycles), and observed at +0.001: the smearing model, not the raw ephemeris, matches. The Type II star is predicted +0.170 (exposure-averaged) and observed +0.085 (ap02 +0.049): same sign, ratio 0.50, consistent with a smaller F146 than I amplitude. At n=2 no population slope, correlation or amplitude ratio is claimed.
- **Saturated diagnostic tier, PSF (n=46).** Slope through origin k={sat['k_origin']:.3f}+/-{sat['k_bootse']:.3f} (bootstrap SE, 2000 resamples), Pearson r={sat['pearson_r']:.3f}, Spearman rho={sat['spearman_rho']:.3f}, OLS intercept {sat['ols_intercept']:+.3f}; sign agreement {sat['sign_agree_abspred_gt0p10']:.2f} among 22 stars with |pred|>0.10. RMS observed 0.112 mag, RMS residual 0.097 mag, RMS predicted 0.160 mag. Median-MJD predictions give the same slope (k={satmed['k_origin']:.3f}, r={satmed['pearson_r']:.3f}) because most matched Cepheids have P>1 d. Frozen |predicted| bins (med|dD21|): 0-0.05 n=14: 0.011; 0.05-0.15 n=16: 0.059; 0.15-0.30 n=12: 0.074; 0.30-0.50 n=4: 0.181. Period bins: P<1 n=2 med 0.047; 1-3 d n=21 med 0.028; 3-10 d n=21 med 0.080; >=10 d n=2 med 0.326.
- **Saturated tier, aperture check.** ap02 deltas for the same 46 stars: k={satap['k_origin']:.3f}+/-{satap['k_bootse']:.3f}, r={satap['pearson_r']:.3f}, RMS observed 0.699 mag. Aperture epoch medians of saturated stars are dominated by saturation/bleed systematics and carry no phase signal; PSF wing fits retain a diluted signal. Neither is a clean amplitude: saturation compresses PSF fluxes, so k=0.35 on saturated photometry must not be read as the true F146/I amplitude ratio (the one unsaturated star with a large prediction gives 0.50, with n=1).
- **Controls.** (C1) Random-phase permutation (1000 shuffles of predictions among tier stars): saturated-tier permuted slopes have median 0.000 and 90% range -0.181 to +0.173; the real k=0.354 sits at the 100th percentile, and real r=0.504 exceeds the permuted 95th percentile (0.247). I.e. shuffled epochs destroy the signal, as required. (C2) RR Lyrae negative/smearing control (367 unsaturated RRab+RRc, P 0.20-0.98 d): exposure-averaged slope k={rrh['k_origin']:.3f}+/-{rrh['k_bootse']:.3f}, r={rrh['pearson_r']:.3f} (permutation 94th percentile, not significant at the frozen read); median-MJD slope k={rrhmed['k_origin']:.3f}, r={rrhmed['pearson_r']:.3f}. RMS predicted 0.136 (exposure-averaged) / 0.243 (median-MJD) vs RMS observed 0.072: within-epoch coverage (epoch A spans 0.3-1.4 RR cycles) smears epoch medians so neither prediction recovers a coherent delta, while observed |delta| scatter (0.072 RMS) still exceeds the field floor because partial phase coverage differs between epochs. The pipeline therefore does not manufacture slopes for smeared short-period variables. (An 11-star saturated RR subset gives a formally large slope driven by 1-2 points with |pred|>0.1; n=11, not interpreted.) (C3) Field floor: saturated-tier residual RMS 0.097 mag is 5-9x the both-unsaturated field MAD-sigma (0.011-0.027 by mag bin), quantifying per-star corruption under saturation.
- **VMC secondary.** The on-disk VMC table (233 parsed rows) has no Tmax column (columns checked), so only the T0-free test is possible: |sin(pi*dphi)| scaled by AmpKsmag. 99 matched raw at 1 arcsec; 0 unsaturated headline, 39 saturated common-valid. Spearman(|dD21|, proxy)=0.795 (p=1.5e-9); median |dD21| by |sin| tercile bins: 0-0.33 n=3: 0.017; 0.33-0.66 n=12: 0.031; 0.66-1.01 n=24: 0.060. Same qualitative rise as the OGLE test, on a largely overlapping bright population.
- **Colour (descriptive only).** 1006 colours exist for matched stars (third epoch, 2026-11-09/10) but no epoch-A/B colour exists on disk, so no colour-change measurement is possible and none is claimed. Headline stars: c106_158 = +0.099 (1O) and -0.052 (T2CEP); saturated-tier colour quantiles are in the tables bundle. Colours were not used in any tier, prediction or cut.

## Inferred

What is actually measured: (1) a hard limit — in program 1018 the known LMC Cepheid population is almost entirely saturated, so a clean two-epoch amplitude measurement exists for exactly 2 stars, and both are consistent with their published ephemerides once within-epoch smearing and a reduced F146 amplitude are allowed; (2) a diagnostic detection — saturated catalogue PSF epoch deltas still track the OGLE phase prediction with slope 0.35+/-0.15 and r=0.50 (n=46, permutation-clean), with per-star residuals ~0.10 mag, while aperture deltas do not; (3) a validated null — the same machinery returns slope ~0 for RR Lyrae controls whose epoch medians are smeared, and returns ~0 when predictions are shuffled. A reader must not: convert the saturated-tier slope into a true F146/I amplitude ratio (saturation compresses it); treat any saturated star's delta as a measured amplitude (residuals are ~0.1 mag); or extend the n=2 headline agreement into a population statement. The amplitude ratio question (expected k~0.5-0.6 unsaturated) remains open for this field until unsaturated photometry of bright Cepheids exists.

## Confidence

High confidence in the tier collapse (2/48 unsaturated is a direct count under frozen cuts, consistent with the lmcrgb/lmcmira saturation audits) and in the permutation/RR controls (1000 seeded shuffles; 367-star control sample). Moderate confidence in the saturated-tier slope as a detection of retained signal (r=0.50, permutation 100th percentile) but low confidence in its value as an amplitude ratio, by construction under saturation. Low confidence in per-star saturated deltas (residual RMS 0.097 mag vs 0.011-0.027 field floor). Sinusoid-shape error (harmonics ignored), HJD-vs-JD phase offset (at most ~0.02 cycles at P=0.3 d), valid-exposure subsets differing from the full exposure lists used in predictions, and unvetted blending are stated systematics; none is hidden in the headline n=2.

## Left out

- New Cepheid candidates: none searched for, listed or claimed (brief scope); unmatched field stars are not examined here.
- Double-mode Cepheids: their OGLE files are not on disk; not checked.
- Fourier-harmonic light-curve shapes and wing/pixel photometry of saturated stars: not done (catalogue-level test; no pixel verification, no latent test — epoch medians over 216+ exposures, no single-date faint-source claim).
- Colour change between epochs A and B: not measurable (single 1006 colour epoch on disk); colours reported descriptively only.
- Skydex/TNS/SIMBAD per-source checks: not run; every star here is a published OGLE/VMC catalogue object by construction.
- Amendment A1 disclosure: the first measurement run crashed after printing tier stats computed with a loader that dropped OGLE rows with "-" Fourier placeholders; that subset (n=37 SAT) is superseded by the full-sample rerun (n=46) and no frozen cut changed. See RULES.md.

## Open questions

- What unsaturated photometry (shorter exposures, wing-only PSF fits, or defocused reads) would recover F146 amplitudes for the bright Cepheid population at F146 13-18, where the both-unsaturated fraction is ~0 in the current catalogues?
- Does the saturated-PSF slope of 0.35 reflect saturation compression of a true ~0.5-0.6 F146/I ratio, and can that be calibrated with the handful of unsaturated bright Cepheids in other programs?

## Reproduce

The attached code bundle contains the dated frozen rules (with Amendment A1), the step-zero audit, the frozen measurement with permutation, RR Lyrae and VMC controls, the figures, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle (tables.txt) or regenerated by the scripts from the read-only inputs named in reproduce.data_inputs.
"""
open(f"{S}/{ID}.md","w").write(md)
# tables.txt bundle
parts=[]
def add(title,obj):
    parts.append(f"### {title}\n")
    parts.append(obj.to_string(index=False) if hasattr(obj,"to_string") else str(obj))
    parts.append("\n")
add("headline_unsaturated_cepheids",hl[["name","mode","P","AI","pred_exp","pred_med","dphi","sfac","magE1","magE2","D21","dD21","dD21ap","sat1","sat2","n1","n2","mean1018","c106_158","c129_158","sep_as","det","sid"]])
add("tier_stats",st)
add("perm_control",pm)
add("binned",bn)
add("field_noise",fn)
add("saturated_cepheids_perstar",u[u.tier=="SAT"][["name","mode","P","AI","pred_exp","pred_med","dD21","dD21ap","mean1018","sat1","sat2","c106_158"]].sort_values("P"))
try: add("vmc_matched_summary",pd.read_csv(f"{W}/vmc_matched.csv").groupby("tier").agg(n=("dD21","size"),med_abs_dD21=("dD21",lambda x: float(np.median(np.abs(x))))))
except Exception as ex: parts.append(f"### vmc_matched_summary\nnot available: {ex}\n")
open(f"{S}/tables.txt","w").write("\n".join(parts))
for f in ["obs_vs_pred.png","binned_controls.png"]:
    shutil.copy(f"{W}/fig/{f}",f"{S}/{f}")
# entry template copy for stage bundle
shutil.copy(f"{S}/{ID}.md",f"{W}/entry_template.md")
print(f"entry written: {S}/{ID}.md short_description chars={len(short)}")
print("DONE entry")
