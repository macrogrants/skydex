import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Draft generator for muse_voidgal entry (RULES.md frozen 2026-12-13 + amendment A5)."""
import shutil
import numpy as np, pandas as pd
ID="roman-commissioning-void-galaxy-properties-limits"
S=pd.read_csv("work/muse_voidgal/stats.csv"); SC=pd.read_csv("work/muse_voidgal/stats_corrected.csv")
ROT=pd.read_csv("work/muse_voidgal/rotated_stats.csv"); P=pd.read_csv("work/muse_voidgal/planted.csv")
CS=pd.read_csv("work/muse_voidgal/centre_strata.csv")
prim=S[S.primary==1].copy()
merged=prim.merge(SC,on=["prog","variable"],how="left",suffixes=("","_c"))
def passes(r):
    if not (np.isfinite(r.perm_p_corr) and r.perm_p_corr<0.05/9 and np.isfinite(r.random_p_corr) and r.random_p_corr<0.05): return False
    if r.variable!="m158" and np.isfinite(r.matched_median_diff) and np.sign(r.matched_median_diff)!=np.sign(r.wstat_diff): return False
    return True
merged["corr_pass"]=merged.apply(passes,axis=1)
ncorr=int(merged.corr_pass.sum())
passed_list=", ".join(f"{int(r.prog)} {r.variable}" for _,r in merged.iterrows() if r.corr_pass) or "none"
claim_type="null-result"
sd="Matched mag/colour/size distributions inside frozen 2D void apertures vs field controls (1049/1062/1084)"
assert len(sd)<=120
def fmt(r):
    md="n/a (depth-only strata)" if not np.isfinite(r.matched_median_diff) else f"{r.matched_median_diff:+.4f}"
    return (f"| {int(r.prog)} | {r.variable} | {int(r.n_void)} | {r.median_diff:+.4f} | {md} | {r.wstat_diff:+.4f} | "
            f"{r.perm_sd_corr:.4f} | {r.perm_p_corr:.4f} | {r.random_p_corr:.4f} | {r.perm_p:.4f} (superseded) | {'yes' if r.corr_pass else 'no'} |")
prim_table="\n".join(fmt(r) for _,r in merged.iterrows())
sens=S[S.primary==0]
def sfmt(r):
    if int(r.n_void)==0 or int(r.n_ctrl)==0: return f"| {int(r.prog)} | {r.variable} | {int(r.n_void)} | n/a (no finite) | n/a | n/a |"
    return f"| {int(r.prog)} | {r.variable} | {int(r.n_void)} | {r.median_diff:+.4f} | {r.matched_median_diff:+.4f} | {r.perm_p:.4f} |"
sens_table="\n".join(sfmt(r) for _,r in sens.iterrows())
plant_lines="\n".join(f"- {r.variable}: planted {r.planted_shift:+.2f}, recovered {r.recovered_diff:+.4f}, perm p={r.perm_p:.4f}, pass={r.pass_recovery}" for _,r in P.iterrows())
# rotation ranges
rot_lines=[]
for prog in (1049,1062,1084):
    sub=ROT[ROT.prog==prog]
    snap=f"{int(sub.n_snapped.min())}-{int(sub.n_snapped.max())} of {int(sub.n_void_centres_in.iloc[0])}"
    parts=[]
    for vn,col in (("m158","diff_m158"),("C1","diff_C1"),("log10r50","diff_log10r50")):
        v=sub[col].dropna()
        parts.append(f"{vn} [{v.min():+.3f}, {v.max():+.3f}]" if len(v) else f"{vn} [no snapped union]")
    rot_lines.append(f"1049" if False else f"- {prog}: snapped centres per transform {snap}; diffs " + "; ".join(parts) + ".")
rot_text="\n".join(rot_lines)
cs_lines="\n".join(f"- {int(r.prog)} depth bin {int(r.depth_bin)}: {int(r.n_void_centres)} void vs {int(r.n_nonvoid_centres)} non-void eligible centres." for _,r in CS.iterrows())
c1pts=[[int(p),round(float(merged[(merged.prog==p)&(merged.variable=="C1")].iloc[0].wstat_diff),4)] for p in (1049,1062,1084)]
claim=(f"Inside the frozen PR851 2D projected-underdensity apertures (R=4 arcmin) in Roman programs 1049, 1062 and 1084, {ncorr} of 9 corrected primary tests pass the amended frozen rule ({passed_list}), but rotated void-pattern controls reproduce comparable median differences and every depth-matched random-aperture trial required fallback fills, so no void-specific magnitude, colour or size difference is established. Corrected within-stratum differences, original superseded tests, and all control values are tabulated; these are 2D projected apertures, not 3D voids, and no environmental claim beyond the frozen tests is made.")
entry=f"""---
id: {ID}
name: "Roman deep fields (1049, 1062, 1084): properties of galaxies inside projected voids vs matched field controls"
short_description: "{sd}"
claim: "{claim}"
claim_type: {claim_type}
status: candidate
kind: void-galaxy-properties-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/{ID}/fig_distributions.webp
    label: "Normalized m158, C1 colour and log10 r50 histograms for void-union galaxies (blue) vs searched field controls (orange) in 1049 (top), 1062 (middle) and 1084 (bottom). Finite subsets only."
  - src: findings/assets/{ID}/fig_forest.webp
    label: "Corrected (amendment A5) within-stratum weighted median differences for the 9 primary tests, with 1.96x permutation sd (points) and corrected random-aperture 95% intervals (orange). C1=m_short-m158 (F062 in 1049/1062, F106 in 1084)."
  - src: findings/assets/{ID}/fig_random_nulls.webp
    label: "Original full-difference depth-matched random-aperture null distributions (200 trials per field; superseded for claims by amendment A5, retained for transparency); red line is the real void value."
  cutout_label: "Population distributions, not image cutouts (catalogue census)"
  fov_arcsec: 600
  scale_label: "Histograms span the 1st-99th percentile of searched galaxies per panel"
  figure: findings/assets/{ID}/fig_forest.webp
  figure_caption: "Corrected primary median differences with permutation and random-aperture nulls (amendment A5). Rotated-pattern controls reproduce comparable diffs (see text), so passes are not established as void-specific."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1049, 1062, 1084
summary_rows:
- label: "Corrected primary tests passing perm+random+matched-sign"
  value: "{ncorr} of 9 (perm p<0.0056, random p<0.05); not void-specific under rotations"
  dim: "Amendment A5 corrected statistic; original full-diff p-values tabulated as superseded"
- label: "Void-union vs searched-control sizes"
  value: "void union 11183/15023/11550; parent 64073/90041/217586"
  dim: "Searched = within 4 arcmin of any eligible centre; finite-C1 subsets in tables"
- label: "Planted recovery (pipeline only)"
  value: "1062 C1 +0.30 recovered +0.3008; log10 r50 -0.20 recovered -0.1983"
  dim: "Identical statistic/permutation code; not sky evidence"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084 (L3 sky-cell L4 catalogues)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Corrected void-vs-field within-stratum C1 differences: {c1pts[0][1]:+.3f} (1049), {c1pts[1][1]:+.3f} (1062), {c1pts[2][1]:+.3f} (1084); {ncorr}/9 corrected tests pass perm+random, rotations reproduce diffs"
  plot:
    mode: scatter
    x_label: Field (1049, 1062, 1084 as 1, 2, 3)
    y_label: Corrected within-stratum median C1 difference, void minus control (mag)
    series: [{{"label":"corrected C1 difference","points":{c1pts}}},{{"label":"zero","points":[[1,0.0],[2,0.0],[3,0.0]]}}]
reproduce:
  command: "See attached scripts and run_all.sh in the attached code bundle; they rebuild every table from the read-only muse_mergers parent sample, muse_clusters sample2 colours and the frozen muse_voids centres (PR851 apertures)."
  files:
  - path: findings/code/{ID}/01_build.py
    label: attached file 01_build.py
  - path: findings/code/{ID}/02_stats.py
    label: attached file 02_stats.py
  - path: findings/code/{ID}/02b_corrected.py
    label: attached file 02b_corrected.py
  - path: findings/code/{ID}/03_figs.py
    label: attached file 03_figs.py
  - path: findings/code/{ID}/04_checks.py
    label: attached file 04_checks.py
  - path: findings/code/{ID}/05_summary.py
    label: attached file 05_summary.py
  - path: findings/code/{ID}/06_draft.py
    label: attached file 06_draft.py
  - path: findings/code/{ID}/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/{ID}/run_all_gated.sh
    label: attached file run_all_gated.sh
  - path: findings/code/{ID}/RULES.md
    label: attached file RULES.md
  - path: findings/code/{ID}/tables.txt
    label: attached file tables.txt
  - path: findings/code/{ID}/summary.txt
    label: attached file summary.txt
  - path: findings/code/{ID}/stats.csv
    label: attached file stats.csv
  - path: findings/code/{ID}/stats_corrected.csv
    label: attached file stats_corrected.csv
  - path: findings/code/{ID}/random_aperture_stats.csv
    label: attached file random_aperture_stats.csv
  - path: findings/code/{ID}/rotated_stats.csv
    label: attached file rotated_stats.csv
  - path: findings/code/{ID}/matched_counts.csv
    label: attached file matched_counts.csv
  - path: findings/code/{ID}/centre_strata.csv
    label: attached file centre_strata.csv
  - path: findings/code/{ID}/reconciliation.csv
    label: attached file reconciliation.csv
  - path: findings/code/{ID}/planted.csv
    label: attached file planted.csv
  - path: findings/code/{ID}/checks.txt
    label: attached file checks.txt
---

## Boundary with earlier void entries (novelty gate, stated plainly)

This entry is a population-properties measurement inside apertures frozen by an earlier entry; it re-claims none of that entry's results. PR851 (roman-commissioning-void-galaxy-census-limits) defined the 2D void apertures used here and measured void COUNTS/deficits against shuffled controls; it also reported unmatched void-vs-field median magnitudes (22.28 vs 22.39, 22.98 vs 22.95, 22.98 vs 22.93 in 1049/1062/1084) and unmatched median C1 with KS (KS 0.005/0.010/0.151). It did not test size distributions, did not use matched controls, and did not use aperture randomization or rotated apertures as a property null. PR866 (roman-commissioning-1084-void-photoz-slice-limits) tested redshift-slice counts in 1084 only. PR1014 (roman-void-aperture-faint-extended-candidates) measured the RATE of a faint-extended subset (22<=m158<=24 with size cuts) per unit area and pixel-checked candidates; it is a selected-subset rate entry, not a full-population distribution comparison. The frozen rules (attached RULES.md, dated 2026-12-13, written before any property comparison here, with dated amendments A1-A5) state this boundary and a stop-if-duplicate rule; the Skydex index at freeze time listed only PR851 and PR866 for "void". What is new here is exactly: matched (magnitude x depth, or depth-only for magnitude itself) distribution tests for m158, C1 and log10 r50, with depth-matched random-aperture and rotated-aperture controls, for the full parent population.

## Projection caveat (central)

Most sources have no redshift. "Void" means the frozen PR851 2D projected underdensities: 4-arcmin apertures at or below 60 percent of the eligible field-median projected density (depth-qualified coverage at least 90 percent). They are line-of-sight underdensities integrated over all redshifts, NOT 3D voids, with no distance and no 3D membership. In 1084 the PR851 depth-stratified control exceeded the real void fraction (26.7 vs 30.2 percent), so no beyond-depth underdensity is established there; every 1084 result below is conditional on those apertures plus the depth matching in this entry. No environmental claim is made beyond the frozen tests.

## Sample, apertures and matching (frozen before comparison)

Parent galaxies are the read-only muse_mergers consolidated sample (18.0<=m158<=24.0, aper08 S/N>=8, extended, semimajor and r50 >=0.12 arcsec, psf_flags=0, nrows>=3, nvis>=2): 64073 (1049), 90041 (1062), 217586 (1084). In-void = within 4.0 arcmin of any frozen void centre (109/86/87 centres; unions 11183/15023/11550 galaxies, reproducing PR851 exactly as a reconciliation check, see checks.txt); searched = within 4.0 arcmin of any eligible centre; control = searched and not in-void. Colour C1=m_short-m158 comes from a 0.6 arcsec match to the read-only muse_clusters sample2 table (short filter F062 in 1049/1062, F106 in 1084); finite-C1 fractions differ in and out of voids and are tabulated in matched_counts.csv (missing colour is never imputed). Size is r50 (primary log10 r50). Depth proxy = distinct F158 visits of the nearest sky cell, binned 2 / 3 / 4-5 / >=6. Matching strata: for C1 and size, 0.5-mag m158 bins x depth bins; for m158 itself, depth bins only. The explicit matched estimate is a 1:1 nearest-m158 control within the same stratum, without replacement.

## Primary results (9 tests, corrected per amendment A5)

Amendment A5 (dated, in RULES.md) supersedes the originally frozen permutation p-values: the original observed statistic was the full unmatched median difference while within-stratum permutation centres on the stratum-weighted difference, so the original p is composition-biased (e.g. 1049 C1: full diff -0.0001, original perm p=0.0010, matched diff -0.0516). The corrected statistic is the stratum-weighted mean of within-stratum median differences, with permutation (999) and random-aperture (200) p-values recomputed on that statistic (same seeds/strata/draws). Claim rule (amended): corrected perm p<0.05/9=0.0056 (Bonferroni over 9) AND corrected random p<0.05 AND matched-sign agreement. Original perm p-values are shown only as superseded transparency columns; KS values are descriptive in stats.csv.

| Field | Variable | n_void (finite) | full diff | matched diff | corrected wdiff | corr perm sd | corr perm p | corr random p | orig perm p | corr pass |
|---|---|---|---|---|---|---|---|---|---|---|
{prim_table}

Reading: {ncorr} of 9 corrected tests pass ({passed_list}). Sensitivity is the corrected permutation sd in stats_corrected.csv (a shift of about 1.96 sd is the approximate 95% detectable shift). Passing here means only that the within-stratum median difference is inconsistent with the label-permutation and random-aperture nulls at the stated levels -- it does NOT by itself establish a void-interior property, for the rotation reason in the next section. Non-passing tests are stated as no detected difference at that sensitivity, not as proof of identical distributions.

## Aperture-randomization, rotation and fallback controls (why passes are not void-specific)

Random apertures: 200 depth-matched trials per field drew the same number of non-void eligible centres per depth stratum as void centres. In EVERY trial (200/200 in each field, fallback_trials in stats_corrected.csv) at least one stratum had too few non-void centres, so the frozen fallback (fill from other strata) was used every time; the centre counts behind this are:

{cs_lines}

The random-aperture null is therefore only coarsely depth-matched, especially where the deepest/shallowest strata are void-dominated. Original full-diff random trials are in fig_random_nulls.webp (superseded for claims by A5).

Rotated fields (7 non-identity dihedral transforms, snapped to eligible centres within 1.5 arcmin; descriptive, frozen): most transformed centres fall outside the eligible footprint and are dropped, so rotated unions are partial patterns, not equal-area controls:

{rot_text}

Comparable differences under rotated patterns -- with far fewer centres -- mean the primary differences track where eligible/searched sky sits (depth and field geometry) at least as plausibly as they track void interiors. In particular the 1084 corrected C1/log10r50 differences and the 1049 m158 difference are reproduced in sign and most of their magnitude by rotations. That is why the claim above is a limits statement (no void-specific difference established) even where corrected perm/random p-values pass. Per-transform values, snap distances and union sizes are in rotated_stats.csv.

## Sensitivity (descriptive, uncorrected, never claimed)

| Field | Variable | n_void (finite) | full diff | matched diff | orig perm p (uncorr.) |
|---|---|---|---|---|---|
{sens_table}

Semimajor is log10(arcsec); C2=m158-m184 (1049 has no finite C2 in sample2). These rows carry no claim regardless of their uncorrected p-values, and use the original (superseded) permutation definition, retained only as descriptive context.

## Planted recovery (pipeline only)

{plant_lines}

The planted rows inject a known median shift into a fake-void subset of real 1062 controls and run the identical original statistic/permutation code; they measure pipeline recovery, not the sky.

## Limitations and not checked

- Depth matching is coarse (nearest-cell visit bins 2/3/4-5/>=6; the >=6 bin lumps 6 to 47 visits in 1084). Residual within-bin depth differences can produce measured size/colour differences (catalogue sizes are depth-dependent), and the rotation control shows exactly that vulnerability. Cosmic variance between three fields is not folded into Monte Carlo errors.
- 1084 apertures are not established beyond depth steps (PR851 stratified control 30.2% vs real 26.7%). C1 exists only for the sample2-matched, S/N-selected subset (finite fractions in matched_counts.csv); colour results are conditional on that selection. C2 is descriptive only.
- No redshifts are used for any property test here (PR866 covers the 1084 photo-z slice question separately); no 3D void membership, distance or environmental-effect claim is made. NED was not checked. No pixel or latent-image test applies: this is a catalogue-population census on a multi-visit (nvis>=2) parent sample and no source is claimed from a single date/visit.
- Eligible centres are a minority of grid centres (512/377/326 per field after PR851 eligibility); searched/control areas inherit the PR851 coverage proxy (residual <10% aperture holes stated there).
- Amendment A5 changed the claim basis after the original results were seen (flaw documented there); both original and corrected values are bundled so the change is auditable. No other threshold, stratum, field or seed was changed.

## Reproducibility

Attached: frozen RULES.md (2026-12-13, before comparisons; amendments A1-A5 dated therein), scripts 01, 02, 02b, 03-06, run_all.sh and the gated launcher (1 worker, load<27 to start, nothing at >=32, nice/ionice, single-threaded), summary.txt, and the reduced CSVs (stats, stats_corrected, random-aperture, rotated, matched counts, centre strata, reconciliation, planted, checks). Per-galaxy rows are rebuilt by 01_build.py from the read-only parent/sample2/centres products; they are not bundled.
"""
outdir=f"skydex/muse_voidgal/{ID}"; os.makedirs(outdir,exist_ok=True)
open(f"{outdir}/{ID}.md","w").write(entry)
for f in ("fig_distributions","fig_forest","fig_random_nulls"):
    shutil.copyfile(f"work/muse_voidgal/figs/{f}.webp",f"{outdir}/{f}.webp")
parts=[]
for fn in ("summary.txt","stats.csv","stats_corrected.csv","random_aperture_stats.csv","rotated_stats.csv","matched_counts.csv","centre_strata.csv","reconciliation.csv","planted.csv","checks.txt"):
    parts.append(f"### {fn}\n"+open(f"work/muse_voidgal/{fn}").read())
open(f"{outdir}/tables.txt","w").write("\n".join(parts))
print("draft",ID,"claim_type",claim_type,"ncorr",ncorr,"passed",passed_list,"sd_len",len(sd))
