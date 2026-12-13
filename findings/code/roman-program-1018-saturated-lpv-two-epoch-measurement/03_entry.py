import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Entry generator for muse_lmcbrightvar. Reads 01_measure outputs only.
import pandas as pd, numpy as np, shutil, json
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcbrightvar"
ID="roman-program-1018-saturated-lpv-two-epoch-measurement"
S=f"{ROOT}/skydex/muse_lmcbrightvar/{ID}"; os.makedirs(S,exist_ok=True)
st=pd.read_csv(f"{W}/tier_stats.csv"); bn=pd.read_csv(f"{W}/binned.csv")
pm=pd.read_csv(f"{W}/perm_control.csv"); fn=pd.read_csv(f"{W}/field_noise.csv")
sf=pd.read_csv(f"{W}/satfield_control.csv"); inj=pd.read_csv(f"{W}/injections.csv")
summ=json.load(open(f"{W}/summary.json"))
def getg(group,tier):
    s=st[(st["group"]==group)&(st.tier==tier)]
    return s.iloc[0].to_dict() if len(s) else {}
def permrow(group,tier):
    s=pm[(pm["group"]==group)&(pm.tier==tier)]
    return s.iloc[0].to_dict() if len(s) else {}
lpv=getg("OGLE3_LPVall","SAT"); eros=getg("EROS2_LPV","SAT"); vsx=getg("VSX_M_SR","SAT")
gaia=getg("Gaia_LPV","SAT"); rr=getg("OGLE4_RRlyr","HEADLINE")
pe=permrow("EROS2_LPV","SAT"); pv=permrow("VSX_M_SR","SAT"); prr=permrow("OGLE4_RRlyr","HEADLINE")
def injv(P,a,col):
    s=inj[(inj.P_grid==P)&(inj.a_semi==a)]
    return float(s.iloc[0][col]) if len(s) else np.nan
# largest SAT |dD21| per big group (descriptive; none passes the frozen gate)
top_lines=[]
for gname in ["OGLE3_LPVall","EROS2_LPV"]:
    d=pd.read_csv(f"{W}/matched_{gname}.csv"); s=d[d.tier=="SAT"].copy(); s["ad"]=s.dD21.abs()
    for _,r in s.nlargest(3,"ad").iterrows():
        top_lines.append(f"  {gname} {r['name']} ({r['vtype']}): dD21={r.dD21:+.3f}, dD21ap={r.dD21ap:+.3f}, magE1={r.magE1:.3f} magE2={r.magE2:.3f}, sat=({r.sat1:.2f},{r.sat2:.2f}), n=({int(r.n1)},{int(r.n2)})")
top_block="\n".join(top_lines)
sf1418=sf[sf.bin.isin(["14-15","15-16","16-17","17-18"])]
sf_gate_n=int(sf1418.gate_n.sum()); sf_n=int(sf1418.n.sum())
short="1018 saturated LPVs: two-epoch Dmag null vs period scale; med |D| 0.017 mag, 0 gate passers"
assert len(short)<=120, len(short)
md=f"""---
id: {ID}
name: "Roman program 1018: known bright LMC LPVs (Mira/SRV/OSARG) saturated-tier two-epoch Dmag vs period scale (measurement/limits)"
short_description: "{short}"
claim: "For known non-Cepheid bright LMC variables (OGLE-III Mira/SRV/OSARG, EROS-2 LPV, Gaia DR3 LPV and VSX M/SR) matched in the Roman program 1018 footprint, the observed epoch-B-minus-A F146 delta-magnitude (median separation 12.597 d) in the SATURATED tier was measured under rules frozen on 2026-12-13 before any matched delta was computed, and compared with the T0-free period scale |sin(pi*12.597 d/P)| wherever a period is on disk (EROS-2, VSX; OGLE-III LPV and Gaia LPV carry no period in the on-disk ext_all table, so distributions only). The OGLE-III LPV population is entirely saturated at common-valid cuts (876 stars, 0 both-epoch unsaturated; sat fractions 1.000). Its median |delta| is {lpv['med_abs_dD21']:.3f} mag, only slightly above the common-valid saturated-field median ({np.median(sf1418.med_abs):.3f} mag at mean1018 14-18), with 1 of 876 at |delta|>=0.50 mag (a 3.45 mag saturated outlier whose aperture delta has the opposite sign). For EROS-2 LPV saturated stars (n=115, all with periods) median |delta| is {eros['med_abs_dD21']:.3f} mag, Spearman(|delta|, period scale)={eros['spearman_sfac_absd']:.3f} (p={eros['spearman_p']:.2f}; 57th percentile of 1000 permutations), versus {injv(100,0.5,'med_spearman_sample'):.2f} median Spearman and a 53% |delta|>=0.25 mag rate in epoch-mean injections of semi-amplitude 0.5 mag at P=100 d on saturated-field noise (observed: 0/115). VSX M/SR saturated stars (n=18) give Spearman {vsx['spearman_sfac_absd']:.2f} (p={vsx['spearman_p']:.2f}, permutation 95th percentile, not significant). No star in any group passes the frozen UNKNOWN outlier gate (|delta|>=0.50 mag with same-sign aperture delta at least half as large); the saturated-field control passes it 9 times in {sf_n} stars. Aperture (ap02) deltas for saturated LPVs are noise (RMS 0.28-0.35 mag, PSF/aperture sign agreement 0.38-0.56). Conclusion: catalogue PSF epoch medians of saturated long-period variables carry no recoverable 12.6 d period-scale signal in program 1018 — saturation compresses the deltas to near the field floor — unlike the signed Cepheid saturated tier of muse_cephvar18. No new variables are claimed; every star is a published catalogue object. This entry is distinct from cephvar18 (Cepheids only, signed OGLE ephemerides) and from lmcmira (unsaturated bright-red long-trend search, 0/55; its saturated rows were diagnostic aggregates over mostly partial rows, with no period-scale test, no common-valid saturated-field control, and no outlier gate)."
claim_type: null-result
status: candidate
kind: lmc-bright-lpv-saturated-two-epoch-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/{ID}/frac_vs_sfac.png
  figure_caption: "Left: |observed D21| vs T0-free period scale sfac=|sin(pi*12.597 d/P)| for saturated-tier EROS-2 LPV (blue, n=115) and VSX M/SR (red squares, n=18), with EROS binned medians and the common-valid saturated-field median at mean1018 14-18 (dashed, 0.009 mag). No trend is visible. Right: median |observed D21| by catalogue group in the saturated tier vs the same field floor; all groups lie at 0.012-0.062 mag, far below the 0.25 mag line."
  cutouts:
  - src: findings/assets/{ID}/binned_injection.png
    label: "Left: median |observed D21| in frozen sfac bins for EROS-2 LPV saturated stars (flat, Spearman 0.007) and the RR Lyrae unsaturated control (declining, Spearman -0.27: within-epoch smearing invalidates the scale proxy at P<<epoch span). Right: epoch-mean injection recovery frac |Dobs|>=0.25 mag vs period and semi-amplitude on saturated-field noise; the observed EROS-2 saturated rate is 0/115."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- OGLE-III LMC LPV catalogue (Mira/SRV/OSARG positions and types, on disk)
- EROS-2 LPV catalogue (Kim et al. 2014, periods on disk)
- Gaia DR3 variable LPV list and VSX M/SR list (on-disk ext_all table, read-only)
summary_rows:
- label: "Epochs and cadence"
  value: "1018 epoch A 2026-11-17 (217 exposures, median MJD 61361.82019, span 0.287 d) and epoch B 2026-11-29/30 (648 exposures, median MJD 61374.41738, span 0.884 d); median separation 12.597 d"
  dim: "All F146; epoch medians are the lmcmira positional join (mutual NN at most 0.5 arcsec), read-only"
- label: "Saturated tier collapse"
  value: "OGLE3 LPVall: 3162 matched, 876 common-valid, 0 unsaturated / 876 saturated (sat1=sat2=1.000); Gaia LPV 154 SAT / 3 headline; EROS2 LPV 115 SAT / 8 headline; VSX M/SR 18 SAT / 1 headline"
  dim: "Common-valid = n1>=150 & n2>=450; HEADLINE also requires sat<=0.2 both epochs (frozen)"
- label: "EROS2 LPV saturated period-scale test (primary, n=115)"
  value: "med|dD21|={eros['med_abs_dD21']:.3f} mag, RMS {eros['rms_dD21']:.3f}, frac>=0.25 = 0/115; Spearman(|dD21|,sfac)={eros['spearman_sfac_absd']:.3f} (p={eros['spearman_p']:.2f}), permutation percentile {pe.get('percentile',float('nan')):.0f}"
  dim: "All 115 have EROS-2 periods (SAT P median 114 d in step-zero); sfac=|sin(pi*DT/P)|, T0-free"
- label: "OGLE3 LPV saturated distribution (no period on disk)"
  value: "n=876: med|dD21|={lpv['med_abs_dD21']:.3f} mag, RMS {lpv['rms_dD21']:.3f} (one 3.45 mag outlier), frac>=0.25 = {lpv['frac_ge025']*876:.0f}/876; subgroups Mira n=4 med 0.062, SRV n=16 med 0.046, OSARG-AGB n=377 med 0.013, OSARG-RGB n=479 med 0.012"
  dim: "ext_all OGLE3 lpv period is empty for every row (checked); distribution vs saturated field only"
- label: "Saturated-field control (common-valid, matched rows excluded)"
  value: "mean1018 14-18: med|D21| 0.007-0.014 mag by 1-mag bin, RMS 0.020-0.059, frac>=0.25 <=0.0013, frozen-gate passers {sf_gate_n}/{sf_n}"
  dim: "Positional exclusion of all matched catalogue rows; no D21 selection (frozen C2)"
- label: "Frozen UNKNOWN outlier gate"
  value: "0 passers in every group (gate: SAT tier, |dD21|>=0.50, ap02 same sign and >=0.5|dD21|); largest OGLE3 delta (+3.45 mag, ap02 -0.67) fails on aperture sign"
  dim: "Passers would have been tabled as UNKNOWN only; none qualify, so the UNKNOWN table is empty by the frozen rule"
- label: "Injection sensitivity (epoch-mean, saturated-field noise)"
  value: "semi-amp 0.5 mag: frac>=0.25 = 0.76 (P=50 d), 0.53 (100 d), 0.002 (200 d), 0.001 (400 d); median sample Spearman ~0.76-0.78 across cells vs observed 0.007"
  dim: "2000 trials/cell, seed 4242; tests the statistic on unsaturated-equivalent signals, not pixels (stated)"
- label: "RR Lyrae control (unsaturated, n=382)"
  value: "med|dD21|={rr['med_abs_dD21']:.3f} mag, RMS {rr['rms_dD21']:.3f}; Spearman(|dD21|,sfac)={rr['spearman_sfac_absd']:.3f} (negative: smearing)"
  dim: "P 0.23-0.90 d << epoch spans: the T0-free scale proxy is invalid here, as frozen a priori"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 (with program 1006 colours descriptive only); data processed and served by the Roman Science Operations Center at STScI (MAST). Epoch photometry is from the lmcmira positional-join product in this repository, used read-only; OGLE-III, EROS-2, Gaia DR3 and VSX tables are public external tables in the on-disk ext_all table, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1018; OGLE-III/EROS-2/Gaia-DR3/VSX LPV catalogues in on-disk ext_all (read-only)
  release: First public commissioning release (bucket listing of 2026-12-09); ext_all downloaded 2026-12-11
viewer_data:
  export_pill: "Measurement/limits: saturated-tier LPV two-epoch deltas show no period-scale signal; 0 frozen-gate UNKNOWN passers; no new candidates"
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order: step-zero audit (aggregates only), dated frozen rules (with Amendment A1), this measurement with permutation/field/RR controls and injections, figures, and this entry generator, all from read-only earlier products."
  data_inputs: "Read-only lmcmira epochs_all epoch medians (magE1/magE2, ap02, saturation fractions, counts, 1006 colours), read-only ext_all.parquet (cat/name/ra/dec/vtype/period/mag for OGLE3 lpv, EROS2 LPV, GaiaDR3 LPV, VSX M/SR, OGLE4 RR Lyrae), and the 1018 exposure index (mjd_mid lists)."
---

## Evidence

Program 1018 took 865 F146 exposures in two clusters: epoch A on 2026-11-17 (217 exposures, median MJD 61361.82019, span 0.287 d) and epoch B on 2026-11-29/30 (648 exposures, median MJD 61374.41738, span 0.884 d), median separation 12.597 d. Known bright LMC long-period variables change little in 12.6 d even when unsaturated (a Mira of semi-amplitude 1 mag at P=300 d moves at most ~0.26 mag, typically far less), and in these 66 s exposures essentially all of them saturate: step-zero (aggregates only, before any matched delta was computed) found 876 common-valid OGLE-III LPV matches, every one saturated in both epochs (sat fractions 1.000), and only 8 EROS-2 LPV, 3 Gaia LPV and 1 VSX M/SR common-valid stars unsaturated in both epochs. This entry therefore measures the saturated tier itself — the tier every earlier 1018 bright-variable entry could only diagnose — under rules frozen on 2026-12-13. Because no signed ephemeris for these groups is on disk (OGLE-III LPV periods are empty in ext_all; EROS-2 gives periods without epochs; the VSX Epoch column semantics are not documented in any on-disk file — checked at freeze), the frozen prediction is T0-free only: sfac = |sin(pi*12.597 d/P)|, the scale that multiplies a sinusoid semi-amplitude to give the maximum two-epoch delta. Epoch medians are the lmcmira positional join (per-detector mutual nearest neighbours within 0.5 arcsec; sid is the date-B key, never joined across dates), read-only. A per-mag-bin unsaturated-field median offset (+0.014 to +0.019 mag) was subtracted, as in muse_cephvar18.

The saturated-field control is the crux, and it differs from the lmcmira diagnostic aggregates: restricting to common-valid rows (at least 150 epoch-A and 450 epoch-B exposures) and excluding every catalogue-matched row, saturated field stars at mean1018 14-18 have median |D21| of only 0.007-0.014 mag and frac |D21|>=0.25 at most 0.0013. The much heavier tails in the lmcmira 02b diagnostic (frac>=0.25 up to 0.089 at 13-15) come from partial-valid rows, which the frozen common-valid cut removes. Against this floor, a saturated LPV delta must still prove itself with the same-sign aperture check: the frozen UNKNOWN gate requires |dD21|>=0.50 mag, ap02 same sign, and |dD21ap| at least half of |dD21|. This entry is distinct from muse_cephvar18/PR1064 (Cepheids only, SIGNED OGLE ephemerides, saturated slope 0.35 retained — Cepheid periods of days give large signed deltas; LPV periods of 100-1000 d give small unsigned scale factors over 12.6 d), from lmcmira (unsaturated bright-red parents 55 stars, 0 passers; saturated LPVs there were all-rows diagnostic aggregates with no period test, no common-valid field control and no gate), and from the sibling muse_lmcebsat brief (ECL/ELL excluded here by scope; no folders existed at freeze).

## Measured

- **Match and tiers (frozen).** OGLE3_LPVall: ext 7886, matched 3162, common-valid 876 = 0 HEADLINE + 876 SAT (+2286 partial, counts only). Subgroups SAT: Mira 4, SRV 16, OSARG-AGB 377, OSARG-RGB 479. EROS2_LPV: ext 2540, matched 942, 8 HEADLINE + 115 SAT. Gaia_LPV: ext 2867, matched 1052, 3 HEADLINE + 154 SAT (period finite 0/157 common-valid — Gaia pf is essentially empty for LPV in ext_all). VSX_M_SR: ext 895, matched 317, 1 HEADLINE + 18 SAT. RR control (OGLE4 rrlyr in ext_all): matched 780, 382 HEADLINE + 11 SAT. Offsets per group are in the tables; median separations 0.07-0.28 arcsec. Catalogue groups overlap (the same Roman row appears in OGLE3, EROS2, Gaia and VSX lists); counts are per catalogue and are never summed into a unique-star total.
- **EROS2 LPV saturated period-scale test (primary predicted sample, n=115).** med|dD21|={eros['med_abs_dD21']:.3f} mag, RMS {eros['rms_dD21']:.3f}, frac>=0.25 = 0/115, frac>=0.50 = 0/115. Spearman(|dD21|, sfac) = {eros['spearman_sfac_absd']:.3f} (p={eros['spearman_p']:.2f}); Pearson {eros['pearson_sfac_absd']:+.3f}. Permutation control (1000 shuffles of sfac, seed 999): real value at the {pe.get('percentile',float('nan')):.1f}th percentile (permuted median {pe.get('perm_med',float('nan')):.3f}, 95th {pe.get('perm_q95',float('nan')):.3f}) — a null. Frozen sfac bins med|dD21|: 0-0.1 n=21: 0.017; 0.1-0.25 n=32: 0.023; 0.25-0.5 n=12: 0.019; 0.5-0.75 n=6: 0.031; 0.75-1.01 n=44: 0.014 — flat. Period bins: 10-50 d n=47 med 0.015; 50-150 n=15 med 0.019; 150-400 n=37 med 0.021; >=400 n=16 med 0.019 — flat.
- **VSX M/SR saturated (secondary, n=18).** med|dD21|={vsx['med_abs_dD21']:.3f} mag, RMS {vsx['rms_dD21']:.3f}, frac>=0.25 = 0/18. Spearman(|dD21|, sfac) = {vsx['spearman_sfac_absd']:.3f} (p={vsx['spearman_p']:.2f}), permutation percentile {pv.get('percentile',float('nan')):.1f} (permuted 95th {pv.get('perm_q95',float('nan')):.3f}) — not significant at n=18, and the entry draws no conclusion from it beyond the shared null.
- **OGLE3 / Gaia saturated distributions (no period on disk).** OGLE3_LPVall SAT (n=876): med|dD21|={lpv['med_abs_dD21']:.3f}, RMS {lpv['rms_dD21']:.3f}, frac>=0.25 = {lpv['frac_ge025']*876:.0f}/876, frac>=0.50 = {lpv['frac_ge050']*876:.0f}/876. Subgroups: Mira (n=4) med 0.062 RMS 0.067; SRV (n=16) med 0.046 RMS 0.075; OSARG-AGB (n=377) med 0.013 RMS 0.021; OSARG-RGB (n=479) med 0.012 RMS 0.159 (the RMS is the single 3.45 mag outlier below). Gaia_LPV SAT (n=154): med|dD21|={gaia['med_abs_dD21']:.3f}, RMS {gaia['rms_dD21']:.3f}, frac>=0.25 = 0/154. All medians sit within a factor ~2 of the saturated-field median (0.009 mag at 14-18), and the two largest samples (OSARG-AGB/RGB, i.e. the small-amplitude red giants) sit essentially on it.
- **Largest saturated deltas (descriptive; none passes the frozen gate).**
{top_block}
  The OGLE3_LPVall maximum, OGLE-LMC-LPV-45557 (OSARG RGB), has dD21=+3.45 mag but dD21ap=-0.67 mag: opposite aperture sign, epoch-A based on only 158 exposures. It fails the UNKNOWN gate on the aperture condition and is most plausibly a saturated epoch-median artefact, not a variable excursion; it is not tabled as UNKNOWN. Every other group maximum is <=0.19 mag.
- **Frozen UNKNOWN gate (real vs control).** Gate: SAT tier, |dD21|>=0.50, ap02 same sign, |dD21ap|>=0.5|dD21|. Passers: OGLE3 subgroups 0/876, EROS2_LPV 0/115, Gaia_LPV 0/154, VSX_M_SR 0/18 — the UNKNOWN table is empty (outliers_unknown.csv contains only its header). Saturated-field control at the identical gate: {sf_gate_n} passers in {sf_n} common-valid stars at mean1018 14-18 (bins 14-15: 0/180, 15-16: 0/1805, 16-17: 3/5003, 17-18: 6/10693), a rate of ~0.05%. The LPV saturated samples show no excess over this rate at the gate; they show less, because their PSF deltas are compressed below 0.5 mag entirely.
- **Aperture check.** Saturated-tier ap02 deltas are noise-dominated: RMS {lpv['rms_dD21ap']:.2f} mag (OGLE3_LPVall), {eros['rms_dD21ap']:.2f} (EROS2), med|dD21ap| 0.07-0.25 mag by group, PSF/ap02 sign agreement {lpv['sign_agree']:.2f} (OGLE3_LPVall), {eros['sign_agree']:.2f} (EROS2), {gaia['sign_agree']:.2f} (Gaia), {vsx['sign_agree']:.2f} (VSX) — consistent with the lmcmira Amendment A2 diagnostic (43-54% on all matched rows) now measured on common-valid rows. Aperture photometry of saturated cores cannot validate a saturated delta; the gate's ap02 condition is therefore deliberately strict, and its emptiness is reported rather than tuned away.
- **Controls.** (C1) Permutations above. (C2) Saturated field: med|D21| 0.014/0.010/0.007/0.007 mag in bins 14-15/15-16/16-17/17-18, RMS 0.029/0.020/0.056/0.059, frac>=0.25 = 0.000/0.000/0.0010/0.0013 (full table in bundle). The LPV saturated medians (0.012-0.017 for the large samples) exceed the same-mag field median by only ~0.003-0.008 mag. (C3) RR Lyrae unsaturated control (n=382): med|dD21|={rr['med_abs_dD21']:.3f}, RMS {rr['rms_dD21']:.3f}, sign agreement {rr['sign_agree']:.2f} — real short-period variability smeared into epoch medians, as in cephvar18. Its Spearman(|dD21|, sfac) is {rr['spearman_sfac_absd']:.3f} (p={rr['spearman_p']:.1e}, permutation percentile {prr.get('percentile',float('nan')):.1f}): NEGATIVE, because at P<<epoch span sfac does not predict the smeared delta (it anti-predicts it). This frozen-a-priori caveat is why no sfac conclusion is drawn for any P<<span sample, and why the LPV test is restricted to P>=10 d groups. (C4) PSF/aperture agreement above.
- **Injections (frozen, epoch-mean).** Sinusoids added to bootstrap saturated-field deltas (pool n={summ['n_pool']}, mean1018 14-18, matched rows excluded), 2000 trials/cell: frac |Dobs|>=0.25 at semi-amplitude 0.25/0.50/1.00 mag is 0.50/0.76/0.89 (P=50 d), 0.003/0.53/0.78 (P=100 d), 0.002/0.002/0.56 (P=200 d), 0.000/0.001/0.003 (P=400 d). Sample-level (n=115, periods drawn from the empirical EROS2 SAT distribution): median Spearman(|D|,sfac) 0.76-0.78 in every cell. The statistic therefore detects unsaturated-equivalent LPV signals easily; the observed EROS2 SAT sample (0/115 >=0.25 mag, Spearman 0.007) is inconsistent with semi-amplitudes >=0.25 mag at P<=100 d reaching the catalogue PSF medians uncompressed, and with any period-scale signal at the tested amplitudes. This is an epoch-mean injection only; no pixel-level injection was done (stated).
- **Headline (both-unsaturated) tiers.** EROS2_LPV 8 stars med|dD21| 0.007 mag; Gaia_LPV 3 stars 0.006; VSX_M_SR 1 star 0.016; OGLE3 LPV 0 stars. At these sizes no measurement is claimed beyond consistency with the field floor; the per-star listings are in the tables bundle. (EROS2_Mira contributes 7 of the 8 EROS2 headline stars — the faint/far Mira tail — also listed.)
- **Colour (descriptive only).** 1006 colours (third epoch) are recorded per star in the matched tables; no epoch-A/B colour exists on disk and no colour change is claimed or used in any tier, prediction or gate.

## Inferred

What is actually measured: (1) a tier collapse — the known bright LPV population in 1018 is 100% saturated at common-valid cuts for OGLE-III (876/876) and ~93-98% for the other catalogues, so there is no unsaturated LPV two-epoch measurement to make; (2) a saturated-tier null — catalogue PSF epoch-median deltas of saturated Mira/SRV/OSARG stars over 12.6 d are compressed to a median of 0.012-0.024 mag by group, at most ~2x the saturated-field median and with no dependence on the T0-free period scale (EROS2 n=115 Spearman 0.007, permutation-null; VSX n=18 Spearman 0.39, p=0.11, permutation 95th percentile, not significant); (3) an empty frozen outlier gate — 0 UNKNOWN passers against 9/17681 saturated-field gate passers, the single 3.45 mag OGLE3 delta failing on aperture sign. A reader must not: read a saturated LPV delta as a measured amplitude or a period constraint (compression destroys the scale); extend the Cepheid saturated-tier slope (cephvar18, signed predictions, P of days) to long-period variables; or treat the lmcmira all-rows saturated tail fractions (mostly partial-valid rows) as the common-valid noise floor. The contrast with cephvar18 is itself the measurement: at P of days the signed delta reaches 0.1-0.4 mag and survives saturation at reduced slope; at P of 100-1000 d the unsigned delta over 12.6 d is already small and saturation erases what remains.

## Confidence

High confidence in the tier counts (direct frozen-cut counts, step-zero and measurement agree) and in the null period-scale test for EROS2 (n=115, permutation-clean, and injections show the statistic would detect the signal at >=0.25 mag semi-amplitude for P<=100 d in unsaturated-equivalent photometry). Moderate confidence in the group medians as upper-scale statements (medians are robust; the single 3.45 mag outlier is identified and gate-failing). Low confidence in any per-star saturated delta, by construction, and in the VSX n=18 correlation either way. Stated systematics: EROS-2 B-band periods may be aliased for some stars; no per-star amplitudes exist on disk for these groups, so sfac is a scale proxy, not a prediction; blending is not pixel-vetted (nn recorded in tables); valid-exposure subsets differ per star.

## Left out

- Signed predictions: none exist on disk for OGLE3/EROS2/Gaia LPV (no period and/or no epoch); VSX Epoch semantics unverified on disk — no signed delta was computed or claimed.
- Eclipsing/ellipsoidal (ECL/ELL), Delta Scuti and heartbeat samples: out of scope by brief (Mira/SRV/LPV saturated tier); ECL/ELL belong to the sibling lmcebsat brief.
- Pixel/wing photometry of saturated stars and any latent test: not done (catalogue-level test; epoch medians over 216/648 exposures, no single-date faint-source claim; no pixel verification of blends).
- Colour change, periods, and new-variable searches: none (1006 colour is a third epoch, descriptive only; every star here is a published catalogue object).
- Skydex/TNS/SIMBAD per-source checks: not run; novelty is moot for known catalogue stars, and the Skydex index was consulted only via the dedup boundaries above and the published cephvar18/lmcmira entries.
- Failures disclosed: step-zero run 1 grouped ALL EROS2 rows as "LPV" (EB/RRL/CEPH contaminating) — caught from printed vtype counts before any matched delta existed, corrected and rerun before freezing (RULES.md). The first 01_measure run died on a syntax error before computing anything; fixed and rerun. Figure 1 was rendered three times for legend/text overlap; the third render was viewed and is the staged one.

## Open questions

- What unsaturated photometry (shorter exposures, wing-only fits) would recover two-epoch deltas for the bright LPV population at F146 13-18, where the both-unsaturated fraction is ~0 in the current catalogues?
- Do saturated PSF deltas retain ANY long-period signal at larger separations (the 1006-to-1018B 20.5 d baseline in lmcmira colours), or is the compression epoch-median-wide?

## Reproduce

The attached code bundle contains the dated frozen rules (with Amendment A1), the step-zero audit, the frozen measurement with permutation, saturated-field, RR Lyrae and injection controls, the figures, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle (tables.txt) or regenerated by the scripts from the read-only inputs named in reproduce.data_inputs.
"""
open(f"{S}/{ID}.md","w").write(md)
parts=[]
def add(title,obj):
    parts.append(f"### {title}\n")
    parts.append(obj.to_string(index=False) if hasattr(obj,"to_string") else str(obj))
    parts.append("\n")
add("tier_stats",st)
add("perm_control",pm)
add("binned",bn)
add("field_noise_unsat_bins",fn)
add("satfield_control_C2",sf)
add("injections",inj)
add("summary_counts",pd.DataFrame([dict(group=k,**v) for k,v in summ["groups"].items()]))
add("largest_saturated_deltas_descriptive_none_pass_gate",pd.DataFrame(top_lines,columns=["line"]))
try:
    unk=pd.read_csv(f"{W}/outliers_unknown.csv"); add("outliers_unknown_frozen_gate",unk if len(unk) else "EMPTY: 0 gate passers in all groups (header only in outliers_unknown.csv)")
except Exception as ex: parts.append(f"### outliers_unknown_frozen_gate\n0 gate passers (file read: {ex})\n")
for gname in ["EROS2_LPV","Gaia_LPV","VSX_M_SR"]:
    d=pd.read_csv(f"{W}/matched_{gname}.csv"); h=d[d.tier=="HEADLINE"]
    if len(h): add(f"headline_perstar_{gname}",h[["name","vtype","period","sfac","magE1","magE2","dD21","dD21ap","mean1018","sat1","sat2","sep_as","det","sid"]])
open(f"{S}/tables.txt","w").write("\n".join(parts))
for f in ["frac_vs_sfac.png","binned_injection.png"]:
    shutil.copy(f"{W}/fig/{f}",f"{S}/{f}")
shutil.copy(f"{S}/{ID}.md",f"{W}/entry_template.md")
print(f"entry written: {S}/{ID}.md short_description chars={len(short)}")
print("DONE entry")
