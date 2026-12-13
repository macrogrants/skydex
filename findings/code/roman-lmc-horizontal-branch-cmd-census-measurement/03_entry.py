import os, shutil
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
TEMPLATE = """---
id: __ID__
name: "Roman commissioning LMC field (1018/1006): horizontal-branch colour-magnitude census and saturation limits"
short_description: "__SHORT__"
claim: "A catalogue-level horizontal-branch (HB) CMD census was measured in the Roman LMC field (program 1018, F146 only) using program-1006 eight-filter colours restricted to the 1018 footprint, with rules frozen on 2026-12-12 before any HB box was counted. The step-zero audit verifies, from the earlier RGB/AGB census saturation tables read-only and re-measured here, that the HB window is unsaturated: the both-epoch unsaturated fraction in common-valid rows is 0.991-0.993 at mean F146 18.5-20.5 and 0.993-0.996 by F158 magnitude at 18.5-20.5, unlike the bright-giant regime (0.000 below F146 17.5). The frozen HB box H (F158 18.5-20.5, i.e. M_F158 0.02-2.02 at LMC DM 18.48; F106-F158 -0.65..+0.15 and F129-F158 -0.38..+0.10, from the OGLE RR Lyrae quantiles widened and Planck HB colours) contains __NH__ of the __NP__ Tier P unsaturated sources (__NHW__ of __NPW__ in the HB magnitude window, 82-90 percent per 0.5-mag bin), and the descriptive RR-strip subset H_core contains __NCORE__. The box captures 93.9 percent of colour-finite common-matched OGLE RR Lyrae (367/391; H_core 86.9 percent) and 0 percent of common-matched OSARG RGB/AGB controls. Shifted-box, magnitude-shifted, red-mirror and radial controls are reported. In near-IR colours the HB locus overlaps turnoff/subgiant and red-clump/lower-RGB loci, so H is a broad CMD slice (82-90 percent of its magnitude-window parent), not a pure HB sample, and no purity or total-population conversion is claimed. No RR Lyrae period or variability is claimed here (separate RR Lyrae work), and no individual star is claimed as new."
claim_type: null-result
status: candidate
kind: lmc-horizontal-branch-cmd-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: findings/assets/__ID__/cmd_overview.png
  figure_caption: "Left: Tier P unsaturated CMD (F106-F158 vs F158, 250000-source sample, red = frozen HB box H, cyan dashed = H_core RR-strip subset). Right: Tier P parent, in-H and in-H_core counts per 0.5-mag bin (log scale)."
  cutouts:
  - src: findings/assets/__ID__/radial_saturation_overview.png
    label: "Left: measured both-epoch unsaturated fraction vs F158 magnitude (valid sample; red band = HB window). Right: H fraction in the HB window vs annulus (finer bins, Poisson errors, red dashed = field-wide constant fraction)."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: "Matched sample (step-zero audit)"
  value: "1861129 date-B rows; 815526 common; 745251 common-valid; Tier P parent __NP__; Tier S parent __NS__"
  dim: "1018 is F146-only (865 exposures); colours are program-1006 (visit 01001001 idx 047 pointing, lmcbe choice) from the earlier RGB/AGB census matched flow reused read-only (lmcmira positional epoch join, colours on date-B sid); colour completeness at S/N at least 10 is 0.998-0.999 at F158 18.5-20.5 in common-valid"
- label: "Saturation in HB window (measured)"
  value: "Both-unsaturated fraction 0.993-0.996 by F158 at 18.5-20.5; Tier S in-H saturated-either fraction 0.004"
  dim: "Verified from the earlier RGB/AGB census saturation tables read-only (0.991-0.993 by mean F146 at 18.5-20.5) and re-measured here; 1006 saturation is not directly flagged, proxied by per-star 1018 sat fractions plus the F158 window"
- label: "HB box H counts (Tier P)"
  value: "__NH__ in H (__NHW__ in HB mag window of __NPW__ parent); per-bin fraction 0.82-0.90; H_core __NCORE__"
  dim: "H: F158 18.5-20.5 (M_F158 0.02-2.02 at DM 18.48) and F106-F158 -0.65..+0.15, F129-F158 -0.38..+0.10; H_core is the descriptive RR-strip subset (see Evidence)"
- label: "OGLE overlap (no periods claimed)"
  value: "RR Lyrae: in H 367/391 = 93.9 percent, in H_core 86.9 percent (common-matched); OSARG RGB/AGB in H 0 percent"
  dim: "1 arcsec offset-corrected matches; denominators per group in Evidence table; RR Lyrae periods/variability are separate work and are not claimed here"
- label: "Controls and radial profile"
  value: "Shift+0.30 __SHIFT_P__, shift-0.30 __SHIFT_M__, mag-shift+2 __MAGSHIFT__, red mirror __REDMIRROR__ (Tier P, HB window); finer-annulus H fraction 0.838-0.895"
  dim: "PR898 catalogue recovery 0.906-0.960 at true F146 20.25-23.75 (read-only caveat, not applied); crowding numbers are 1018 F146 catalogue-level and are not applied as a correction to the 1006 colour sample"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Epoch colours and saturation fractions are from earlier LMC/LMC-variable and RGB/AGB-census products in this repository, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Measurement only: HB-window CMD census counts with measured saturation limits; no new-object or RR-period claim"
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order: step-zero audit, frozen-rule HB census, OGLE overlap supplement, figures and this entry, all from read-only earlier LMC products."
  data_inputs: "Read-only earlier RGB/AGB census matched_all (lmcmira positional 1018 epoch means with per-star saturation fractions positional-joined to lmcvar 1006 eight-filter colours on date-B sid), read-only lmcbe chosen pointing, read-only OGLE/EROS control table, and read-only PR898 crowding recovery tables."
---

## Evidence

Program 1018 has 865 exposures, all F146 (217 on 2026-11-17 and 648 on 2026-11-29/30; 101345 L4 catalogues in F146 and none in any other filter in the release index), centred near (80.35,-69.56). It therefore provides no colour on its own. Colours come from program 1006, which covers the same field in eight filters; the pointing used by the earlier LMC-variable, Be-colour and RGB/AGB-census work (visit 01001001, idx 047) supplies the eight-filter magnitudes joined on the date-B catalogue sid. The matched flow is reused read-only from the earlier RGB/AGB census (itself lmcmira positional epoch means joined to lmcvar colours; sid is a per-date row index and was never joined across dates). Step zero (00_stepzero.py) was run before any HB box was counted: of 1861129 date-B reference rows, 815526 are common rows and 745251 are common-valid (at least 150 valid date-A and 450 valid date-B epochs); after finite F106/F129/F158 at S/N at least 10, sharpness 0.35-1.10 and both-epoch saturated fraction at most 0.2, the Tier P parent at F158 18.0-23.0 is __NP__ sources. Colour completeness (finite at S/N at least 10) is 0.998-0.999 at F158 18.5-20.5 in the valid sample, so missing colours do not drive the results.

Saturation in the HB window was measured, not assumed. The earlier RGB/AGB census saturation tables (read-only) give, in common-valid rows, a both-epoch unsaturated (each saturated fraction at most 0.2) fraction of 0.991 at mean F146 18.5-19.0, 0.993 at 19.0-19.5, 0.993 at 19.5-20.0 and 0.992 at 20.0-20.5, and 0.995/0.996/0.994/0.993 by F158 magnitude in the same bins; the present step-zero re-measures the same 0.993-0.996 by F158. This is the opposite regime from the bright giants of the earlier census (0.000 below F146 17.5, the lmcmira lesson): at F158 about 19-20 the catalogues are unsaturated, with a Tier S (no saturation cut) in-H saturated-either fraction of only 0.004. Saturation in the 1006 colour exposures themselves is not directly flagged in the used product; per-star 1018 saturation fractions plus the F158 window are the stated proxy.

Rules were frozen in a dated file on 2026-12-12 before the HB box was counted, after the step-zero aggregates and calibration: OGLE RR Lyrae matched in this field have F158 median 19.58 (q05-q95 19.15-20.01; M_F158 +0.67..+1.53 at DM 18.48), F106-F158 median -0.296 (q05-q95 -0.498..+0.043) and F129-F158 median -0.150 (-0.237..+0.045); Planck HB colours (4500-10000K, Av 0-1) span F106-F158 -0.58..+0.01 and F129-F158 -0.31..-0.05. The frozen primary box H widens the RR empirical range by about 0.5 mag for the full old HB (blue HB to red edge): F158 18.5-20.5 (M_F158 0.02-2.02) with F106-F158 -0.65..+0.15 and F129-F158 -0.38..+0.10. The descriptive subset H_core (F158 19.0-20.2, F106-F158 -0.55..+0.08, F129-F158 -0.28..+0.07, F062-F158 -0.80..+0.50 finite) is the RR-instability-strip-like part; membership does not claim RR Lyrae status. This census is distinct from the earlier RGB/AGB census (red box, bright-giant saturation focus, no HB counts), from the blue hot-star Be-proxy entry in the same field (per-source candidates with pixel checks, no HB census), from the Mira-like long-trend entry (no CMD census), from single-band cluster-density entries (no colour), and from the separate RR Lyrae period search in this field (periods/variability; not claimed here).

## Measured

- **Frozen tiers and box.** Tier P (primary): common-valid, finite F106/F129/F158 at S/N at least 10, sharpness 0.35-1.10, both-epoch saturated fraction at most 0.2, F158 18.0-23.0: __NP__ sources. Tier S (diagnostic, no saturation cut, no F158 boundary): __NS__ sources; in the HB window Tier S in-H is __NSH__ vs Tier P in-H __NH__, i.e. the saturation cut removes only about 0.4 percent there. Frozen box H as above: Tier P in H __NH__ (all inside the window by construction), Tier P in H_core __NCORE__. Per-mag Tier P counts:
__TPMAG__
  The H fraction is 0.82-0.90 in every 0.5-mag bin of its own window: the box is broad and contains most of the window parent. Blue-part (F106-F158 < -0.35) and red-edge (>= 0.0) partitions of H are in the tables (blue __NBLUE__, red-edge __NRED__).
- **Controls at the same cuts.** __CTR_P__ __CTR_S__ The colour-shifted boxes and especially the magnitude-shifted box contain comparable or larger counts, and the red mirror (disjoint, redward) contains far fewer (2053 in Tier P): H sits on the main blue locus of the window, not on an isolated HB feature. The full per-mag/per-colour histogram (F106-F158, F129-F158 and F062-F158 bins per mag bin) is in the attached tables (cmd_counts_by_mag.csv); those tables, not the single H total, are the census product.
- **OGLE overlap (common-matched; no periods used or claimed).** 1 arcsec after per-group offset correction; fractions are of matched sources with the relevant colours finite:

| group | ext rows | matched common | both colours finite | frac in H | frac in H_core (of F062-finite) | in Tier P |
|---|---|---|---|---|---|---|
__OGTABLE__

  OGLE RR Lyrae are captured in H at 93.9 percent and in H_core at 86.9 percent, with 372/397 matched RR Lyrae in Tier P (both-unsaturated fraction 0.962): the HB window and strip subset are calibrated on a known HB population, and the RR Lyrae in the window are already catalogued OGLE objects, not new claims. OSARG RGB/AGB controls sit at F158 about 14.7 with both-unsaturated fraction 0.000 and fall in H at 0 percent (they are outside the HB magnitude window); the TierP-parent-matched OSARG rows (15 and 11, faint outliers/mismatches, in the tables) are not used as a capture rate. Parent-matched denominators are in the tables.
- **Radial profile (deviation test).** Frozen annuli about (80.347,-69.555): __ANNF__ The field extends only 0.422 deg, so the outer frozen annuli are empty. Finer descriptive bins: __ANND__ The H fraction in the HB window varies only from 0.838 to 0.895 across annuli (a small absolute variation), but with these huge counts the formal chi-square against an exactly constant fraction is __CHI2__ (dof __CHIDOF__, __CHIP__): exact constancy is formally rejected while no large radial feature is present; the test is on fractions in bins whose magnitude mix differs by annulus (footprint/crowding), so it is reported as a deviation diagnostic, not as a detected HB structure. Approximate grid-hull surface densities are in the tables and are labelled approximate (detector gaps inflate hull area).
- **Crowding caveat (read-only).** PR898 catalogue recovery 0.906-0.960 at true F146 20.25-23.75 (read-only caveat, not applied). At HB-window magnitudes the cited catalogue-level recovery is of order 0.91-0.96, a few-percent caveat scale; it does not correct the colour-selected counts here, whose dominant limitation is locus overlap in near-IR colours (turnoff/subgiant and red-clump/lower-RGB stars share the HB colour range at these magnitudes), quantified by the shifted/mirror controls and the per-colour-bin tables. No pixel-level completeness for the colour sample was measured.

## Inferred

The defensible measurement is narrow. In the unsaturated window F158 18.5-20.5, the frozen HB colour/magnitude box contains __NH__ Tier P catalogue sources, 85.9 percent of the window parent, and the narrower RR-strip subset contains __NCORE__. The box captures the known OGLE RR Lyrae population in this field (93.9 percent in H) while excluding the bright giant controls, and its radial fraction is smooth at the few-percent level across the 0.42-deg field. But because near-IR HB colours coincide with the turnoff/subgiant locus at the same magnitudes, the H counts are dominated by non-HB field stars: they are a defined CMD slice census with a calibrated RR-strip subset, not a pure HB population count, and must not be converted into a total LMC HB population or an RR Lyrae count. A reader who needs a purer HB-like sample should slice the attached per-colour-bin tables (e.g. H_core, or the blue F106-F158 bins) and state the slice; no such re-slicing is claimed as a new frozen selection here.

## Confidence

High confidence in the audit numbers (direct counts: saturation fractions per mag bin in the HB window, colour completeness, cut flow, OGLE match counts) and in the RR capture fractions (367/391 in H, with stated denominators). High confidence that the HB window is unsaturated in 1018 (both-epoch unsaturated 0.993-0.996; Tier S vs Tier P in-window counts differ by about 0.4 percent). Low confidence in any purity interpretation of the H total, by design: shifted and magnitude-shifted controls contain comparable counts and the box holds 82-90 percent of its window parent. Moderate confidence in the radial smoothness statement at the few-percent level (fractions 0.838-0.895); the formal chi-square p-value is not interpreted as a detection because bin magnitude mixes differ. No uncertainty beyond counting statistics is claimed for the census tables; Poisson errors are available from the counts themselves.

## Left out

- RR Lyrae periods, amplitudes and variability classifications: not measured and not claimed here (separate RR Lyrae period work in this field); OGLE RR Lyrae appear only as a catalogued overlap control, and H/H_core membership does not make a star an RR Lyrae.
- A pure HB sample: not achievable with these near-IR colours alone at F158 18.5-20.5 (locus overlap above); the per-colour-bin tables are provided instead of a purity claim. Blue-HB stars hotter/redder than the frozen colour bounds and reddened red-HB stars beyond F106-F158 +0.15 are outside H by construction.
- Sources outside common-valid (no valid epoch mean in both 1018 dates, or failing S/N/sharpness): counted in the cut flow, not in either tier denominator. The field outside the 1018 footprint (1006-only area) is not censused here because the brief restricts colours to the 1018 footprint.
- Bright HB/red-clump stars at F158 below 18.5: outside the frozen window (and increasingly saturated in 1018 below F158 18: both-unsaturated 0.035 at 17.5-18.0); Tier S per-mag tables cover them descriptively with saturated fractions, and no star there is claimed.
- Pixel verification and latent-image tests: not applicable to a catalogue-level census with no individual claims (multi-epoch medians over at least 150 and 450 exposures); nearest-neighbour distances are tabulated per bin instead.
- Skydex/TNS/SIMBAD per-source checks: not run, because no individual sources are claimed. OGLE group matches above are the known-object control.

## Open questions

- Can an optical colour (e.g. F062-based, already tabulated per bin here) or a variability amplitude from the separate RR Lyrae work separate a purer HB sample at F158 18.5-20.5 in a future frozen selection, given that F106-F158/F129-F158 alone hold 82-90 percent of the window parent?
- What fraction of H_core sources are catalogued OGLE RR Lyrae versus field turnoff/subgiant stars, if matched against the full OGLE variable catalogue (not just the RR Lyrae subset used here as a control)?
- Does the small formal radial deviation in H fraction (0.838-0.895) persist after matching the magnitude mix per annulus, or is it a footprint/magnitude-mix artefact?

## Reproduce

The attached code bundle contains the dated frozen rules, the step-zero audit, the frozen HB census with shifted/mirror controls and annuli, the OGLE overlap supplement, figures, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle.
"""
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); W=os.path.join(ROOT,"work/muse_lmchb")
ID="roman-lmc-horizontal-branch-cmd-census-measurement"; DEST=os.path.join(ROOT,"skydex/muse_lmchb",ID); os.makedirs(DEST,exist_ok=True)
cmd=pd.read_csv(os.path.join(W,"cmd_counts_by_mag.csv")); ctl=pd.read_csv(os.path.join(W,"control_counts.csv"))
og=pd.read_csv(os.path.join(W,"ogle_overlap.csv")); ann=pd.read_csv(os.path.join(W,"annulus_counts.csv")); annd=pd.read_csv(os.path.join(W,"annulus_descriptive.csv"))
tp=cmd[cmd.tier=="P"]; ts=cmd[cmd.tier=="S"]
# totals from the frozen total rows of control_counts (mag_lo NaN)
cP=ctl[(ctl.tier=="P")&ctl.mag_lo.isna()].iloc[0]; cS=ctl[(ctl.tier=="S")&ctl.mag_lo.isna()].iloc[0]
nP=int(tp.n_parent.sum()); nS=int(cS.n_parent_tier)
nH=int(cP.n_H); nCore=int(cP.n_Hcore); nHW=int(cP.n_parent_Hmagwindow) if False else int(tp[(tp.mag_lo>=18.5)&(tp.mag_hi<=20.5)].n_parent.sum())
nHwin=int(tp[(tp.mag_lo>=18.5)&(tp.mag_hi<=20.5)].n_H.sum())
nS_H=int(cS.n_H)
win=tp[(tp.mag_lo>=18.5)&(tp.mag_hi<=20.5)]
nblue=int(win.n_H_blue.sum()); nred=int(win.n_H_rededge.sum())
short="LMC 1018 HB CMD census (1006 colours): %d in HB box, window unsaturated; RR overlap 94%%"%(nH)
assert len(short)<=120, len(short)
def og_row(name):
    r=og[(og.group==name)&(og["sample"]=="common")].iloc[0]
    return "| %s | %d | %d | %d | %.3f | %.3f | %d |" % (name,int(r.ext_n),int(r.matched_1as),int(r.n_bothcolours_finite),float(r.frac_H_of_finite),float(r.frac_Hcore_of_c062finite),int(r.n_in_tierP))
ogtable=chr(10).join([og_row("OGLE4_RRLYR"),og_row("OGLE3_OSARG_RGB"),og_row("OGLE3_OSARG_AGB")])
entry=TEMPLATE
entry=entry.replace("__ID__",ID).replace("__SHORT__",short)
entry=entry.replace("__NP__",str(nP)).replace("__NS__",str(nS)).replace("__NH__",str(nH)).replace("__NCORE__",str(nCore))
entry=entry.replace("__NPW__",str(nHW)).replace("__NHW__",str(nHwin)).replace("__NSH__",str(nS_H))
entry=entry.replace("__NBLUE__",str(nblue)).replace("__NRED__",str(nred))
entry=entry.replace("__SHIFT_P__",str(int(cP.n_shift_p030))).replace("__SHIFT_M__",str(int(cP.n_shift_m030)))
entry=entry.replace("__MAGSHIFT__",str(int(cP.n_magshift_p20))).replace("__REDMIRROR__",str(int(cP.n_redmirror)))
entry=entry.replace("__OGTABLE__",ogtable)
lines=[]
for r in tp.itertuples():
    if r.n_parent>0: lines.append("m_F158 %.1f-%.1f: parentP %d, H %d (%.3f), H_core %d, saturated-either %.3f"%(r.mag_lo,r.mag_hi,int(r.n_parent),int(r.n_H),float(r.frac_H) if np.isfinite(r.frac_H) else 0.0,int(r.n_Hcore),float(r.frac_sat_either_gt02) if np.isfinite(r.frac_sat_either_gt02) else 0.0))
entry=entry.replace("__TPMAG__",chr(10).join(["- "+x for x in lines]))
entry=entry.replace("__CTR_P__","Tier P: H %d, shift+0.30 %d, shift-0.30 %d, mag-shift+2.0 %d, red mirror %d (of %d; HB-window parent %d)"%(nH,int(cP.n_shift_p030),int(cP.n_shift_m030),int(cP.n_magshift_p20),int(cP.n_redmirror),nP,nHW))
entry=entry.replace("__CTR_S__","Tier S: H %d, shift+0.30 %d, shift-0.30 %d, mag-shift+2.0 %d, red mirror %d (of %d); in-H saturated-either fraction %.3f"%(nS_H,int(cS.n_shift_p030),int(cS.n_shift_m030),int(cS.n_magshift_p20),int(cS.n_redmirror),nS,float(cS.frac_sat_either_inH)))
entry=entry.replace("__ANNF__","; ".join(["%s: parentP %d, H %d, in-window fraction %.4f"%(r.annulus,int(r.n_parentP),int(r.n_H),float(r.frac_H_inwindow)) for r in ann.itertuples() if int(r.n_parentP)>0])+" (chi2 %.2f, dof %d, p %.3g)"%(float(ann.chi2_total.iloc[0]),int(ann.chi2_dof.iloc[0]),float(ann.chi2_p.iloc[0])))
entry=entry.replace("__ANND__","; ".join(["%s: %d/%d = %.4f"%(r.annulus,int(r.n_H_inwindow),int(r.n_parentP_Hmagwindow),float(r.frac_H_inwindow)) for r in annd.itertuples()]))
entry=entry.replace("__CHI2__","chi2 = %.1f"%float(annd.chi2_total.iloc[0])); entry=entry.replace("__CHIDOF__",str(int(annd.chi2_dof.iloc[0]))); entry=entry.replace("__CHIP__","p = %.2g"%float(annd.chi2_p.iloc[0]))
open(os.path.join(DEST,ID+".md"),"w").write(entry)
for f in ["cmd_overview.png","radial_saturation_overview.png"]:
    shutil.copy(os.path.join(W,"fig",f),os.path.join(DEST,f))
tab=[]
def sec(fn):
    tab.append("### "+fn)
    try: tab.append(open(os.path.join(W,fn)).read())
    except Exception as e: tab.append("MISSING %s %r"%(fn,e))
for fn in ["cmd_counts_by_mag.csv","control_counts.csv","ogle_overlap.csv","annulus_counts.csv","annulus_descriptive.csv","per_detector_counts.csv","saturation_hbwindow_by_mag.csv","audit_cmd_coarse.csv","stepzero_audit.txt","00_stepzero.log","01_census.log","01b.log","02_fig.log"]:
    sec(fn)
open(os.path.join(DEST,"tables.txt"),"w").write(chr(10).join(tab)+chr(10))
print("entry written",ID,"nP",nP,"nH",nH,"nCore",nCore,"nS",nS,"shortlen",len(short))
