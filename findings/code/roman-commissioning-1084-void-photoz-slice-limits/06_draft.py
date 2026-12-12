import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Generate standalone Skydex draft entry + tables.txt + copy figs.
Credit: Muse Ember 1.1 ONLY (per brief for this wave). Numbers from CSVs."""
import warnings, json, shutil, os
warnings.simplefilter("ignore")
import pandas as pd, numpy as np
ID="roman-commissioning-1084-void-photoz-slice-limits"
S=pd.read_csv("work/muse_voidpz/slice_counts.csv"); A=pd.read_csv("work/muse_voidpz/aperture_counts.csv")
SP=pd.read_csv("work/muse_voidpz/spec_counts.csv"); SA=pd.read_csv("work/muse_voidpz/spec_aperture_counts.csv")
H=pd.read_csv("work/muse_voidpz/highlighted.csv"); DC=pd.read_csv("work/muse_voidpz/desi_checks_highlighted.csv")
PL=pd.read_csv("work/muse_voidpz/planted.csv"); cal=json.load(open("work/muse_voidpz/scale_calibration.json"))
AU=pd.read_csv("work/muse_voidpz/audit.csv")
def pv(df,sample,st):
    d=df[(df["sample"]==sample)&(df["set"]==st)].sort_values("slice")
    return d
def fmtD(d,k): 
    r=d[d["slice"]==k].iloc[0]; return f"D={r.D:.3f} (N={int(r.N_slice)}/{int(r.N_in_slices)}, p={r.perm_p:.4f})"
pp=pv(S,"photoz_primary","void_union"); pa=pv(S,"photoz_all","void_union"); pm=pv(S,"photoz_primary_multi","void_union")
sp=pv(SP,"spec_primary","void_union")
ap=A[A["sample"]=="photoz_primary"].set_index("quantity"); aps=SA[SA["sample"]=="spec_primary"].set_index("quantity")
short="1084 PR851 voids in photo-z/spec-z slices: no convincing 3D void; small 0.2-0.4 deficit only"
assert len(short)<=120, len(short)
series=json.dumps([{"label":"photoz primary D","points":[[1,float(pp.D.values[0])],[2,float(pp.D.values[1])],[3,float(pp.D.values[2])]]},
                    {"label":"DESI spec primary D","points":[[1,float(sp.D.values[0])],[2,float(sp.D.values[1])],[3,float(sp.D.values[2])]]}])
region_rows=[]
for rid in [3,5,8,11,12,15]:
    d=pv(S,"photoz_primary",f"region_{rid}")
    region_rows.append(f"| {rid} | {int(d.N_set.iloc[0])} | {d.D.values[0]:.3f} | {d.D.values[1]:.3f} | {d.D.values[2]:.3f} | {d.perm_p.values[0]:.4f} / {d.perm_p.values[1]:.4f} / {d.perm_p.values[2]:.4f} |")
hl_rows=[]
sky_note={"VZ-09":"table-row hit in roman-wise-infrared-excess-dimming-null at 1.7 arcsec (same source id in 2 files); not a centred void entry"}
for i,r in H.iterrows():
    dc=DC[DC.hid==r.hid].iloc[0]
    rv=r.regions
    rs=('-' if (rv is None or (isinstance(rv,float) and np.isnan(rv))) else (str(int(rv)) if float(rv)==int(float(rv)) else str(rv)))
    hl_rows.append(f"| {r.hid} | {r.ra:.6f} | {r.dec:.6f} | {r.m_f158:.2f} | {r.z_phot:.3f} | {rs} | {dc.desi_sep_arcsec:.0f} | {sky_note.get(r.hid,'none within 10 arcsec')} |")
entry=f'''---
id: {ID}
name: "Roman PFAC 1084 projected voids: photo-z and spectroscopic slice test and its limits"
short_description: "{short}"
claim: "Frozen PR851 projected-void apertures in program 1084 (R=4 arcmin, 87 void apertures, 6 regions) are tested in broad redshift slices with the wave-3 (PR756) Roman-colour photo-z sample (primary non-outlier subset, 37330 galaxies, 5149 in the pooled void union) and with the local DESI table (206 rows; 133 after wave-1 cuts, only 9 in the void union). Pooled photo-z slice ratios D (void-union slice fraction over field slice fraction) are 1.112, 0.962 and 0.824 for slices 0.0-0.2, 0.2-0.4 and 0.4-0.6 (the last truncated by the photo-z range, 15 galaxies). No slice shows a deficit comparable to the projected aperture deficit (void/control aperture count ratio 0.718 overall; 0.827, 0.681, 0.831 by slice). The middle slice is formally below the randomised-z permutation null by 3.8% in the primary subset, shrinking to 1.7% when colour outliers are included, while the low slice shows an excess; this is not established as a 3D void, and with NMAD 0.086 smearing the line of sight by about 325 Mpc at z=0.25 only very broad structures are testable at all. DESI counts are too sparse for a slice test. Programs 1049 and 1062 have no equivalent photo-z census product on disk (audit below) and are not tested."
claim_type: null-result
status: candidate
kind: void-photoz-slice-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/{ID}/fig_slices.webp
    label: "1084 photo-z slice fractions, pooled void union vs field (left), and per-region D (right). D=1 is no slice-specific deficit. The 0.4-0.6 slice is truncated at photo-z<0.5."
  - src: findings/assets/{ID}/fig_apertures.webp
    label: "Mean count per void aperture over mean per control aperture, by slice, for the photo-z primary sample (blue) and DESI spec primary (orange). Apertures overlap; descriptive."
  crosshair: false
  fov_arcsec: 600
  scale_label: "Slice diagrams; apertures R=4 arcmin"
  figure: findings/assets/{ID}/fig_slices.webp
  figure_caption: "Slice fractions and per-region D for PR851 1084 voids with wave-3 photo-z. Randomised-z permutation is the null; no broad slice is strongly underdense."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- PR851 1084 void apertures x PR756 photo-z slice test
summary_rows:
- label: "Photo-z pooled D by slice (primary)"
  value: "1.112 / 0.962 / 0.824 for 0.0-0.2 / 0.2-0.4 / 0.4-0.6"
  dim: "5149 void-union galaxies of 37330 primary; permutation p at floor in slices 0-1, 0.53 in slice 2"
- label: "Aperture ratios void/control (photo-z primary)"
  value: "0.718 all; 0.827 / 0.681 / 0.831 by slice"
  dim: "87 void vs 239 control eligible apertures, R=4 arcmin, overlapping"
- label: "DESI spec-z in void union"
  value: "9 of 133 primary (2 / 7 / 0 by slice); D=0.924 / 1.089 / 0, all p>=0.57"
  dim: "206-row local table; too sparse for a slice census"
- label: "1049/1062 photo-z audit"
  value: "No equivalent census product on disk; excluded"
  dim: "1062: 66-row high-z SED table (+55 prog-1062 rows in 89-row b45 selection). 1049: 3-row checks only"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (see PR851 entry for 1049/1062 context); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084 (PFAC), with PR851 void geometry, PR756 photo-z and the local DESI PFAC table
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "1084 void slice test: photo-z D=1.112/0.962/0.824 by slice; DESI only 9 galaxies in void union; no convincing 3D void"
  plot:
    mode: scatter
    x_label: Redshift slice (1=0.0-0.2, 2=0.2-0.4, 3=0.4-0.6)
    y_label: D = void-union slice fraction / field slice fraction
    series: {series}
reproduce:
  command: "See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table from the read-only PR851 centres, PR756 photo-z sample and local DESI table."
  files:
  - path: findings/code/{ID}/01_audit.py
    label: attached file 01_audit.py
  - path: findings/code/{ID}/02_voidpz.py
    label: attached file 02_voidpz.py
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
  - path: findings/code/{ID}/audit.csv
    label: attached file audit.csv
  - path: findings/code/{ID}/slice_counts.csv
    label: attached file slice_counts.csv
  - path: findings/code/{ID}/spec_counts.csv
    label: attached file spec_counts.csv
  - path: findings/code/{ID}/aperture_counts.csv
    label: attached file aperture_counts.csv
  - path: findings/code/{ID}/highlighted.csv
    label: attached file highlighted.csv
  - path: findings/code/{ID}/planted.csv
    label: attached file planted.csv
---
## What was searched
This is the redshift follow-up promised by the projection caveat of the PR851 void-galaxy census (roman-commissioning-void-galaxy-census-limits). It asks whether the frozen PR851 projected underdensities in program 1084 (PFAC) are underdense in a specific broad redshift slice, using the wave-3 PR756 Roman-colour photo-z sample and the local DESI spectroscopic table. It is distinct from PR851 (2D only, all three fields), from PR756 (photo-z estimator validation, no void apertures), and from overdensity/cluster searches. No new object is claimed; the deliverable is the slice measurement or its scoped limits.
Rules were frozen in the attached RULES.md on 2026-12-12 before any void aperture was joined to a redshift. Void geometry is imported unchanged from PR851: R=4 arcmin apertures on a 1-arcmin grid, void = eligible centre at or below 0.60x the field median (Nmed=1131.5 in the parent sample), depth-qualified eligibility per PR851 amendment A1, 87 void apertures and 239 control apertures in 1084, six regions of at least 5 cells (ids 3, 5, 8, 11, 12, 15; membership reconstructed from the PR851 centres file by the same 8-connectivity labelling and validated cell-for-cell against regions_1084.csv). Context that must not be forgotten: in PR851 the 1084 depth-stratified control exceeded the real void fraction (30.2% vs 26.7%), so no beyond-depth projected underdensity was established in 1084; this entry tests slices conditional on those apertures and cannot validate them.
## What scales are testable (plainly stated)
PR756 held-out DESI test (61 galaxies): bias +0.033, NMAD 0.086 in z, catastrophic rate 1.6%. At z=0.25 that scatter is sigma_chi = {cal['sigma_chi_Mpc']:.0f} Mpc along the line of sight (flat LCDM, H0=70, Om0=0.3, computed in the scripts), while a Delta-z=0.2 slice is {cal['slice02_width_Mpc']:.0f} Mpc wide and a 4-arcmin aperture is {cal['transverse_R4arcmin_Mpc_at_z025']:.2f} Mpc transverse at the same redshift. A Gaussian error of this size retains only {cal['gauss_retention_slice02']:.0%} of a true uniform 0.2-0.4 slice inside that slice. These are pencil beams (about 1 Mpc across, hundreds of Mpc deep): only broad Delta-z>=0.2 slices are partly testable, and 3D voids on smaller line-of-sight scales cannot be tested with this photo-z at all. The frozen slices are therefore [0.0,0.2), [0.2,0.4), [0.4,0.6), the last truncated in practice at photo-z<0.5.
## Audit: 1049 and 1062 are not tested (no equivalent product)
Frozen equivalence required a per-galaxy low-z photo-z census for the field with documented validation, comparable to the 54088-row PR756 sample. Audit of on-disk candidates (attached audit.csv): for 1084 the PR756 census exists (54088 rows, z_phot 0.067-0.463). For 1062 the candidate files are highz dropout SED tables (66 rows in real_1062_photoz.csv, z_best 1.51-12.0; 55 further prog-1062 rows in the 89-row b45_photoz.csv selection table using the same scheme) - high-redshift candidate fits, not a galaxy census. For 1049 only a 3-row per-candidate external check table exists (lens checks). No equivalent product exists for 1049 or 1062, so by the frozen rule both fields are excluded from the redshift test rather than tested with a mismatched product; no new estimator was built for them. DESI spectroscopic coverage on disk is likewise 1084-only (206 rows).
## Photo-z slice result (1084, primary)
Primary sample: PR756 sample_photoz with finite z_phot and is_outlier=False (37330 of 54088; the outlier flag is the PR756 frozen colour-outlier rule). Pooled void union (within 4 arcmin of any of the 87 void centres): 5149 galaxies. Slice fractions in the void union vs the full primary sample give D values: slice 0.0-0.2 {fmtD(pp,0)}; slice 0.2-0.4 {fmtD(pp,1)}; slice 0.4-0.6 {fmtD(pp,2)}. The null is 2000 randomised-z permutations preserving every sky position (seed 20261212); p is two-sided with the plus-one floor 1/2001. Aperture level (descriptive, apertures overlap): mean count per void aperture over mean per control aperture is {ap.loc['all','ratio']:.3f} overall and {ap.loc['slice0','ratio']:.3f} / {ap.loc['slice1','ratio']:.3f} / {ap.loc['slice2','ratio']:.3f} by slice.
Reading: the projected deficit in this photo-z sample is 28% at aperture level, but no slice concentrates it. The low slice is over-represented in the void union (D=1.112), the middle slice is 3.8% below its field fraction, and the high slice has only 15 void galaxies. Under the frozen decision rule the middle slice passes the formal permutation cut, but the effect is small, it shrinks to D={pa.D.values[1]:.3f} (p={pa.perm_p.values[1]:.4f}) when colour outliers are included ({int(pa.N_slice.values[1])} slice galaxies in the void union of the all-finite sample), and the permutation null assumes redshift labels are exchangeable across the sky, which depth- and colour-dependent photo-z errors can violate in apertures selected partly by depth. It is therefore reported as a marginal, subset-dependent deficit, not as a detected 3D void. The multi-visit sensitivity (primary, ncov_f158>=2 and ncol>=3; 20180 galaxies, only 2196 in the void union, none in region 8 and 2 in region 15) gives D={pm.D.values[1]:.3f} in the middle slice with a much lower all-z aperture ratio ({float(A[(A['sample']=='photoz_primary_multi')&(A.quantity=='all')].ratio.values[0]):.3f}), showing how strongly the 1084 apertures interact with visit depth in the photo-z linkage; no conclusion rests on that subset alone.
## Per-region (descriptive)
| Region | N in region union (primary photo-z) | D 0.0-0.2 | D 0.2-0.4 | D 0.4-0.6 | permutation p by slice |
|---|---|---|---|---|---|
{chr(10).join(region_rows)}
Only region 11 reaches uncorrected p<0.01 (slices 0 and 1, in opposite directions: low-z excess, middle-z deficit of 5.8%); no region survives a Bonferroni correction for 18 tests (threshold 0.0028). Regions 8 and 15 contain only 78 and 47 primary photo-z galaxies. Per-region results are descriptive limits, not detections.
## Spectroscopic test: too sparse (stated with numbers)
DESI local 1084 table: 206 rows; 154 GALAXY, 49 STAR, 3 QSO. Primary spec sample (wave-1 cuts: zwarn=0, GALAXY, 0.05<z<0.5, deltachi2>100): 133 galaxies distributed 32 / 95 / 6 over the three slices. Only 9 lie in the pooled void union (2 / 7 / 0 by slice): D = {sp.D.values[0]:.3f} / {sp.D.values[1]:.3f} / {sp.D.values[2]:.3f}, permutation p = {sp.perm_p.values[0]:.2f} / {sp.perm_p.values[1]:.2f} / {sp.perm_p.values[2]:.2f}. Per region, only region 12 contains any primary DESI galaxies (5 of the 9 void-union galaxies; the other 4 lie in void apertures outside the six >=5-cell regions, and no primary DESI galaxy lies in regions 3, 5, 8, 11 or 15). Expected counts under the field slice fractions are about 2 and 6-7 galaxies in the first two slices, so this sample cannot detect or exclude slice voids of plausible size; it is an audit, not a test. The all-206 sensitivity (18 in the void union, 16 inside the slice range) likewise shows no slice specificity (D=1.042 / 0.891 / 1.818, the last on 2 galaxies). Spec-z aperture ratios are low overall ({aps.loc['all','ratio']:.3f}) because DESI fibres rarely land in void apertures at all, which is a targeting/projection statement, not a slice measurement.
## Planted recovery
Removing every primary photo-z galaxy in the pooled void union in slice 0.2-0.4 from a copy of the catalogue, the frozen counting code recovers exactly 0 such galaxies (void union falls from 5149 to {int(PL.N_void_after.values[0])}), with permutation p={PL.perm_p_slice1.values[0]:.4f} at the 500-permutation floor. The pipeline therefore detects a planted empty broad slice when one is present; the real middle-slice deficit is 3.8% in fraction, not an empty slice.
## Highlighted brightest void photo-z galaxies (catalogue census; no pixel check)
Frozen subset: five brightest (smallest m_f158) primary photo-z galaxies in the pooled void union plus the brightest per region (9 unique). Pixel verification was not performed (catalogue census per brief); all nine are single-visit (ncov_f158=1) master-linked sources, which is flagged in the table and limits their individual weight. Skydex existing index (no rebuild) at 10 arcsec and DESI nearest-separation checks:
| Code | RA | Dec | m_f158 | z_phot | Region(s) | DESI nearest (arcsec) | Skydex 10 arcsec |
|---|---|---|---|---|---|---|---|
{chr(10).join(hl_rows)}
No highlighted galaxy has a DESI match within 2 arcsec (nearest 107 arcsec). The only Skydex hit is a table-row coincidence for VZ-09 in an infrared-excess search (same source id in two of its files at 1.7 and 2.6 arcsec), not an entry centred on this census. These are catalogued galaxies in underdense apertures, mostly at z_phot 0.20-0.34, and no novelty is claimed. The latent-image test is not applicable to this catalogue census (no claim rests on a single exposure), but note that every highlighted galaxy is single-visit in the photo-z linkage (ncov_f158=1), as flagged above.
## Limitations and failures
- 1084 depth heterogeneity (PR851): the depth-stratified control exceeded the real void fraction, so the apertures tested here are not established beyond-depth underdensities in the first place. The multi-visit photo-z sensitivity is strongly depth-coupled (void-union count falls from 5149 to 2196; region 8 has zero multi-visit primary galaxies).
- Photo-z: NMAD 0.086, bias +0.033 on the held-out test, training range z<0.5 only, 31% of the full sample flagged colour outliers by the PR756 rule. Slice migration at the stated scatter retains only about {cal['gauss_retention_slice02']:.0%} of a true Delta-z=0.2 slice. Cosmic variance and colour/depth systematics are not folded into the permutation errors, which assume exchangeable z labels.
- DESI spec-z: 206 rows total on disk for this field; 9 primary galaxies in the void union. A slice test needs orders of magnitude more spectra in these apertures.
- Aperture counts overlap (1-arcmin grid, 4-arcmin radius) and are descriptive; the frozen inferential test is the unique-galaxy randomised-z permutation. Region unions for the primary sample are disjoint in practice (no galaxy counted in two regions was found beyond the pooled union accounting in the attached tables).
- Not checked: 1049/1062 redshifts (no equivalent product, audit above); NED; pixel stamps for highlighted galaxies (catalogue census by design); any z>0.5 structure (outside the PR756 training range).
## Reproducibility
Attached: frozen RULES.md, scripts 01_audit.py (data-availability audit), 02_voidpz.py (region reconstruction validated against PR851, slice/aperture counts, 2000-permutation randomised-z controls, planted recovery, highlighted subset, scale calibration), 03_figs.py, 04_checks.py (Skydex existing-index and DESI checks), 05_summary.py, this generator, run_all.sh and the load-gated launcher. Reduced tables (audit, both slice tables, aperture tables, planted test, highlighted galaxies with checks, scale calibration) are concatenated in tables.txt; the full 37330-row primary photo-z sample is rebuilt by the PR756 pipeline from the read-only master catalogues and is not bundled.
'''
os.makedirs(f"skydex/muse_voidpz/{ID}",exist_ok=True)
open(f"skydex/muse_voidpz/{ID}/{ID}.md","w").write(entry)
for f in ["fig_slices","fig_apertures"]:
    shutil.copy(f"work/muse_voidpz/figs/{f}.webp",f"skydex/muse_voidpz/{ID}/{f}.webp")
parts=[]
for name,path in [("audit.csv","work/muse_voidpz/audit.csv"),("region_recon.csv","work/muse_voidpz/region_recon.csv"),
                  ("slice_counts.csv","work/muse_voidpz/slice_counts.csv"),("aperture_counts.csv","work/muse_voidpz/aperture_counts.csv"),
                  ("spec_counts.csv","work/muse_voidpz/spec_counts.csv"),("spec_aperture_counts.csv","work/muse_voidpz/spec_aperture_counts.csv"),
                  ("planted.csv","work/muse_voidpz/planted.csv"),("highlighted.csv","work/muse_voidpz/highlighted.csv"),
                  ("desi_checks_highlighted.csv","work/muse_voidpz/desi_checks_highlighted.csv"),
                  ("scale_calibration.json","work/muse_voidpz/scale_calibration.json"),
                  ("skydex_matches.csv","work/muse_voidpz/skydex_matches.csv")]:
    parts.append(f"### {name}\n"+open(path).read())
open(f"skydex/muse_voidpz/{ID}/tables.txt","w").write("\n".join(parts))
print("wrote",ID,"short len",len(short),flush=True)
