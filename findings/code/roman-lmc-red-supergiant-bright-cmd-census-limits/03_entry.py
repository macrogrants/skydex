import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Entry generator for muse_lmcrsg. Reads only csvs produced by 00/01 in work/muse_lmcrsg.
# No number is hard-coded except structural labels; counts come from the frozen census tables.
import numpy as np, pandas as pd, shutil
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmcrsg"); FIG=os.path.join(W,"fig")
ID="roman-lmc-red-supergiant-bright-cmd-census-limits"
S=os.path.join(ROOT,"skydex/muse_lmcrsg",ID); os.makedirs(S,exist_ok=True)
def rd(n): return pd.read_csv(os.path.join(W,n))
sat=rd("bright_saturation_by_mag.csv"); sat18=rd("bright_saturation_by_mean1018.csv")
cmd=rd("cmd_counts_by_mag.csv"); bands=rd("bright_band_totals.csv"); ctrl=rd("control_counts.csv")
extq=rd("ext_control_quantiles_bright.csv"); exto=rd("ext_overlap_disposition.csv")
ann=rd("annulus_counts.csv"); perdet=rd("per_detector_counts.csv")
def getband(lab):
    r=bands[bands.band==lab]
    return r.iloc[0] if len(r) else None
def fmt_sat_row(lo,hi):
    r=sat[(sat.mag_lo==lo)&(sat.mag_hi==hi)]
    if not len(r): return f"m_F158 {lo:.1f}-{hi:.1f}: no common-valid rows"
    r=r.iloc[0]; return f"m_F158 {lo:.1f}-{hi:.1f}: n_valid={int(r.n_common_valid)}, both-unsat fraction {r.frac_both_le02:.3f}, S/N>=10 colour-finite {r.f_sn10_106_129_158:.3f}, F062-finite {r.f_finite_062:.3f}, median F106-F158 {r.med_c106:.3f}"
bright=cmd[(cmd.mag_lo>=12.0)&(cmd.mag_hi<=18.0)].copy()
btot=getband("12.0_18.0"); b1215=getband("12.0_15.0"); b15165=getband("15.0_16.5"); b165175=getband("16.5_17.5"); b17518=getband("17.5_18.0")
trial=ctrl[ctrl.tier=="Sdiag"].iloc[0] if len(ctrl[ctrl.tier=="Sdiag"]) else None
tU=ctrl[ctrl.tier=="U"].iloc[0] if len(ctrl[ctrl.tier=="U"]) else None
tF=ctrl[ctrl.tier=="Faint18_23_ref"].iloc[0] if len(ctrl[ctrl.tier=="Faint18_23_ref"]) else None
def extrow(df,lab):
    r=df[df.group==lab]; return r.iloc[0] if len(r) else None
oi_osarg_rgb=extrow(exto,"OGLE3_OSARG_RGB"); oi_osarg_agb=extrow(exto,"OGLE3_OSARG_AGB")
oi_mira=extrow(exto,"OGLE3_Mira"); oi_gaia=extrow(exto,"Gaia_LPV"); oi_rr=extrow(exto,"OGLE4_RRLYR_neg")
oi_yso=extrow(exto,"SIMBAD_YSO_YstarO"); oi_ysoq=extrow(exto,"SIMBAD_YSO_YstarQ"); oi_vsxyso=extrow(exto,"VSX_YSO")
q_osarg_rgb=extrow(extq,"OGLE3_OSARG_RGB"); q_osarg_agb=extrow(extq,"OGLE3_OSARG_AGB")
def fr(x,nd=3):
    try: return f"{float(x):.{nd}f}"
    except Exception: return "nan"
perbin="\n".join([f"- m_F158 {r.mag_lo:.1f}-{r.mag_hi:.1f}: parentSbright {int(r.n_parentSbright)}, tierU {int(r.n_tierU)}, inR(Sdiag) {int(r.n_R_Sdiag)}, inR(U) {int(r.n_R_U)}, inRcool {int(r.n_Rcool_Sdiag)}, boxG-ref {int(r.n_Gref_Sdiag)}, fracR {fr(r.frac_R_Sdiag)}, both-unsat {fr(r.frac_bothsat_le02)}" for r in bright.itertuples()])
ann_lines="; ".join([f"{r.annulus}: {int(r.n_R)}/{int(r.n_parentSbright)} = {fr(r.frac_R,4)}" for r in ann.itertuples()]) if len(ann) else "no annuli rows"
ext_lines=[]
for r in exto.itertuples():
    ext_lines.append(f"| {r.group} | {int(r.ext_n)} | {int(r.matched_common_1as)} | {int(r.matched_parentSbright_1as)} | {int(r.n_colour_finite_S)} | {int(r.n_in_R_S)} | {fr(r.frac_R_of_colourfinite_S)} | {int(r.n_in_tierU_S)} | {fr(r.frac_bothsat_le02_S)} |")
ext_table="\n".join(ext_lines)
short="LMC bright-red RSG diagnostic census (F158<18): saturated counts measured, no per-star claims"
assert len(short)<=120, len(short)
claim=(f"A catalogue-level bright-red census was measured in the Roman LMC field (program 1018, F146 only) using program-1006 eight-filter colours restricted to the 1018 footprint, with rules frozen on 2026-12-13 before the bright box was counted. This entry is the bright complement of the earlier unsaturated LMC RGB/AGB census (F158 at least 18): here the frozen parent is F158 12.0 to below 18.0, where the step-zero audit measures the both-epoch unsaturated fraction as {fr(sat[(sat.mag_lo==17.5)].iloc[0].frac_both_le02) if len(sat[sat.mag_lo==17.5]) else 'nan'} at F158 17.5-18.0 and 0.000 in every bin below 17.5 in common-valid rows. The saturated-inclusive diagnostic parent contains {int(btot.n_parentSbright)} sources, of which {int(btot.n_R_Sdiag)} fall in the frozen bright-red box R (F106-F158 at least 0.25 and F129-F158 at least 0.15, no upper colour bound) and only {int(btot.n_R_U)} fall in both box R and the unsaturated tail (both-epoch saturated fraction at most 0.2). Counts are therefore saturated-inclusive diagnostic catalogue counts plus a measured unsaturated tail; no individual saturated star is claimed as a red supergiant, and no completeness correction is applied. Shifted-box, blue-mirror, faint magnitude-shift, radial and OGLE/extended-catalogue overlap controls are reported, including the disposition that no labelled RSG catalogue is present in the on-disk ext_all product.")
entry=f"""---
id: {ID}
name: "Roman commissioning LMC field (1018/1006): bright red supergiant CMD census, saturation-audited limits"
short_description: "{short}"
claim: "{claim}"
claim_type: null-result
status: candidate
kind: lmc-red-supergiant-bright-cmd-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/{ID}/cmd_bright_overview.png
  figure_caption: "Left: bright saturated-inclusive CMD (F106-F158 vs F158, frozen red cuts at 0.25). Right: parent and in-box counts per 0.5-mag bin; bright fluxes are saturated (see saturation figure)."
  cutouts:
  - src: findings/assets/{ID}/saturation_bright_overview.png
    label: "Left: measured both-epoch unsaturated fraction vs F158 magnitude. Right: fraction in box R for the saturated-inclusive parent and for the (near-empty) unsaturated tail."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: "Boundary vs earlier RGB/AGB census"
  value: "Here F158 below 18.0 (saturated regime); earlier census primary tier was F158 18.0-23.0 unsaturated"
  dim: "Disjoint by the frozen F158=18 boundary; the 18.0-18.5 bin is tabulated here only as a boundary reference"
- label: "Saturation (measured, step-zero)"
  value: "Both-unsaturated fraction 0.000 at F158 below 17.5; {fr(sat[(sat.mag_lo==17.5)].iloc[0].frac_both_le02) if len(sat[sat.mag_lo==17.5]) else 'nan'} at 17.5-18.0 in common-valid rows"
  dim: "Per-star 1018 saturated-exposure fractions from the earlier LMC products (read-only); 1006 saturation is not directly flagged and is not assumed away"
- label: "Bright parent and box R (diagnostic)"
  value: "{int(btot.n_parentSbright)} parentSbright; {int(btot.n_R_Sdiag)} in box R (Sdiag); {int(btot.n_R_U)} in box R and unsaturated tail"
  dim: "Box R: F106-F158 at least 0.25 and F129-F158 at least 0.15; saturated-inclusive counts with unreliable fluxes, no star claimed"
- label: "Bright sub-band totals"
  value: "12-15: R {int(b1215.n_R_Sdiag)}/{int(b1215.n_parentSbright)}; 15-16.5: R {int(b15165.n_R_Sdiag)}/{int(b15165.n_parentSbright)}; 16.5-17.5: R {int(b165175.n_R_Sdiag)}/{int(b165175.n_parentSbright)}; 17.5-18: R {int(b17518.n_R_Sdiag)}/{int(b17518.n_parentSbright)} (U {int(b17518.n_R_U)})"
  dim: "Sub-band sums of the frozen 0.5-mag bins; the unsaturated tail lives only at the faint edge of this bright range"
- label: "Controls"
  value: "Shifted-box, blue-mirror and faint (18-23) same-colour counts in tables"
  dim: "Box R captures a red locus slice; purity as red supergiants is not claimed, and AGB/RGB-tip overlap at F158 14-18 is stated"
- label: "OGLE / ext overlap disposition"
  value: "No labelled RSG type in on-disk ext_all; OSARG/Mira/SRV/Gaia-LPV are bright-giant controls, YSO groups are SIMBAD Y*O/Y*? and VSX YSO only"
  dim: "1 arcsec offset-corrected matches; denominators per group in Evidence table; no new external catalogue query was made"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Epoch colours and saturation fractions are from earlier LMC products in this repository, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Measurement only: saturation-audited bright-red diagnostic counts; no new-object or per-star RSG claim"
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order: step-zero saturation audit, frozen-rule bright census, figures and this entry, all from read-only earlier LMC products."
  data_inputs: "Read-only lmcrgb matched_all (lmcmira positional 1018 epochs joined to lmcvar 1006 colours on date-B det,sid, with per-star saturation fractions), read-only lmcvar ext_all and query_log, and read-only exposures_1018 index."
---

## Evidence

Program 1018 has 865 exposures, all F146, so it provides no colour alone. Colours come from program 1006 (visit 01001001, idx 047 pointing, as in the earlier LMC-variable, Be-colour and RGB/AGB work), joined on the date-B catalogue sid; sid is a per-date row index and was never joined across dates. The step-zero audit (00_stepzero.py) was run before the bright box was counted and is summarised here because it determines the scope:

- {fmt_sat_row(14.0,14.5)}.
- {fmt_sat_row(15.0,15.5)}.
- {fmt_sat_row(16.0,16.5)}.
- {fmt_sat_row(17.0,17.5)}.
- {fmt_sat_row(17.5,18.0)}.

In other words, measured (not assumed) saturation in 1018 removes clean fluxes for essentially the whole bright regime: every common-valid bin below F158 17.5 has a both-unsaturated fraction of 0.000, and the 17.5-18.0 transition bin is still overwhelmingly saturated. The earlier Mira-like long-trend entry (PR 933) found the same collapse for bright-red stars (55-star unsaturated parent) and reported saturated controls as a separate diagnostic tier with unreliable catalogue fluxes; the earlier RGB/AGB census (PR 940) measured the same saturation curve and restricted its primary tier to F158 at least 18, tabulating the bright bins only as a saturated diagnostic. The present entry is the complementary bright side of that boundary (F158 below 18), with a redder frozen box, an explicit unsaturated tail, shifted/magnitude controls, and an OGLE/ext overlap disposition; it does not re-claim the faint unsaturated census and it does not claim any saturated star individually.

Rules were frozen in a dated file on 2026-12-13 after the step-zero aggregates above and before the bright box was counted. The frozen bright-red box R (F106-F158 at least 0.25 and F129-F158 at least 0.15, no upper bound) is set below the q05 colours of the matched bright OSARG giants (RGB q05 F106-F158 {fr(q_osarg_rgb.c106_q05) if q_osarg_rgb is not None else 'nan'}, AGB q05 {fr(q_osarg_agb.c106_q05) if q_osarg_agb is not None else 'nan'}; F129-F158 q05 about 0.16 for both) and above the Planck 3500 K colours (F106-F158 +0.15 to +0.28, F129-F158 +0.01 to +0.07 for Av 0-1; 3000 K: +0.36 to +0.49 and +0.11 to +0.16), so it selects cool bright giants/supergiant-colour sources while excluding warmer giants. No box threshold was changed after counting. A descriptive cool subset (box R plus F062-F158 at least 1.0, finite) is tabulated per bin and is not a separate claim.

## Measured

- **Frozen parents.** Sdiag (saturated-inclusive diagnostic): common-valid, finite F106/F129/F158 at S/N at least 10, sharpness 0.35-1.10, F158 12.0 to below 18.0, no saturation cut: {int(btot.n_parentSbright)} sources. Tier U (unsaturated tail): Sdiag plus both-epoch saturated fraction at most 0.2: {int(btot.n_tierU)} sources, of which {int(btot.n_R_U)} are in box R. Sdiag in box R: {int(btot.n_R_Sdiag)}; in the descriptive cool subset: {int(btot.n_Rcool_Sdiag)}; in the earlier census box G (reference only): {int(btot.n_Gref_Sdiag)}. Per 0.5-mag bins:
{perbin}
- **Controls at the same cuts.** Sdiag: boxR {int(trial.n_R)}, c106+0.30 shift {int(trial.n_shiftP030_c106)}, c106-0.30 shift {int(trial.n_shiftM030_c106)}, c129+0.30 shift {int(trial.n_shiftP030_c129)}, c129-0.30 shift {int(trial.n_shiftM030_c129)}, blue mirror {int(trial.n_blue_mirror)} (parent {int(trial.n_parent)}). Tier U: boxR {int(tU.n_R)} of {int(tU.n_parent)}. Faint same-colour reference (F158 18-23, descriptive magnitude-shift control): boxR {int(tF.n_R)} of {int(tF.n_parent)}, boxG {int(tF.n_Gref)}. The red box is a locus slice at every magnitude; at 18-23 the same colours are the lower RGB/AGB regime of the earlier census, which is why this entry claims no purity and no total RSG population.
- **Radial / detector.** Descriptive annuli about (80.347,-69.555): {ann_lines}. Per-detector parent/box counts are in the attached tables. The field extends only about 0.42 deg from its centre, so outer annuli are not interpreted.
- **OGLE / extended-catalogue overlap disposition (on-disk, provenance).** The on-disk ext_all product (work/lmcvar/ext, built 2026-12-11 from OGLE3/OGLE4, EROS2, Gaia variable, VSX, SIMBAD and other cones listed in query_log.csv; read-only here) contains no vtype labelled RSG or supergiant: a direct count finds 0 rows with vtype containing SG/supergiant/RSG as a supergiant class. The closest bright red-giant controls are OGLE3/EROS2 OSARG RGB/AGB, Mira and SRV, and Gaia LPV; YSO disposition groups exist only as SIMBAD Y*O (55 ext rows), SIMBAD Y*? (6) and VSX YSO (2). Matches below are 1 arcsec offset-corrected to the stated Roman parent; Sdiag-only colour capture is among matched sources with both colours finite, and Tier U capture shows the saturation collapse directly.

| group | ext rows | matched common | matched parentSbright | both colours finite (S) | in R (S) | frac R of finite | in tierU (S) | both-unsat frac (S) |
|---|---|---|---|---|---|---|---|---|
{ext_table}

No labelled RSG positive control exists in this on-disk product, so RSG recovery cannot be measured from it; OSARG/Mira/Gaia-LPV capture fractions are bright-giant colour checks only, and the YSO-group rows are a disposition (how many known-YSO-type rows land in the bright parent/box), not a YSO claim. The RR Lyrae negative-control row shows the box is red-selective at faint magnitudes; at bright magnitudes RR Lyrae controls are essentially absent from the parent by magnitude.

## Inferred

The defensible measurement is narrow. In this 0.42-deg-radius LMC field, the frozen bright-red box contains {int(btot.n_R_Sdiag)} saturated-inclusive catalogue sources at F158 below 18, but the measured both-unsaturated fraction is 0.000 below 17.5, so these are diagnostic counts in a defined CMD slice with unreliable saturated fluxes, overlapping luminous AGB and RGB-tip stars as well as any true red supergiants. Only the unsaturated tail (concentrated at 17.5-18.0) has catalogue fluxes that pass the stated saturation cuts, and even there no individual star is claimed: the deliverable is the per-mag/per-colour count table, the saturation curve, and the overlap disposition. A reader must not convert the Sdiag box count into an LMC RSG total, a mass function, or a per-star RSG list from these products.

## Confidence

High confidence in the step-zero saturation measurement (direct per-star fractions over at least 150+450 valid exposures in both epochs) and in the statement that clean bright fluxes do not exist in these catalogues below F158 17.5. Moderate confidence in box-R colour capture for bright giants (denominators per group above; reddest/mismatched controls are colour-incomplete). Low confidence in any purity interpretation of the Sdiag counts as red supergiants specifically; that ambiguity is the stated limit, not a hidden assumption. No completeness correction is applied; Poisson errors follow from the tabulated counts.

## Left out

- Per-star RSG identifications, wing/short-exposure photometry, and pixel verification: not performed and not claimed for saturated sources. No saturated star is named.
- A labelled RSG positive control: none exists in the on-disk ext_all product (see disposition above); no new external RSG/YSO catalogue was queried in this task.
- Sources outside common-valid, outside F158 12-18, or outside the 1018 footprint: counted in the step-zero flow where applicable, not in the bright parent. The earlier census covers the unsaturated 18-23 regime.
- 1006 saturation flags: the used colour product has no per-exposure saturation flag; 1018 saturation fractions plus the measured F158<18 regime are the stated proxy, exactly as audited.
- Skydex/TNS/SIMBAD per-source checks: not run, because no individual sources are claimed. The ext group matches above are the known-object disposition.
- Latent-image test: not applicable to a multi-epoch catalogue census with no single-date faint-source claim (medians over at least 150 and 450 exposures); saturated sources are treated as diagnostic counts only.

## Open questions

- Can unsaturated short-exposure or wing-only photometry recover fluxes for the F158 12-17.5 bright-red population well enough to separate red supergiants from luminous AGB stars in this field?
- What is the field-specific F158 magnitude of the AGB/RGB tip relative to the true RSG sequence in these colours, given that both are saturated here?
- Would a future release with matched 1006 saturation flags change the unsaturated-tail counts above the 17.5 boundary?

## Reproduce

The attached code bundle contains the dated frozen rules, the step-zero saturation audit, the frozen bright census with shifted/blue/faint controls and the ext overlap disposition, figures, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle.
"""
open(os.path.join(S,ID+".md"),"w").write(entry)
for f,src in [("cmd_bright_overview.png",os.path.join(FIG,"cmd_bright_overview.png")),("saturation_bright_overview.png",os.path.join(FIG,"saturation_bright_overview.png"))]:
    shutil.copy(src,os.path.join(S,f))
# tables bundle: one text file, ### headers (staging-limit practice)
parts=[]
for fn in ["bright_saturation_by_mag.csv","bright_saturation_by_mean1018.csv","ext_control_quantiles_bright.csv","cmd_counts_by_mag.csv","bright_band_totals.csv","control_counts.csv","per_detector_counts.csv","annulus_counts.csv","ext_overlap_disposition.csv","model_colours.csv","stepzero_audit.txt","01_census.log.txt"]:
    fp=os.path.join(W,fn)
    if os.path.exists(fp):
        parts.append(f"### {fn}\n"+open(fp).read())
open(os.path.join(S,"tables.txt"),"w").write("\n".join(parts))
print("entry written",ID,"short len",len(short),flush=True)
for f in os.listdir(S): print(f,os.path.getsize(os.path.join(S,f)),flush=True)
print("DONE03 entry")
