import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import json, shutil
import numpy as np, pandas as pd, yaml

ID="roman-pfac-grism-prism-line-synthesis"
SRC=os.path.join("skydex/muse_linesynth",ID)
os.makedirs(os.path.join(SRC,"attach"),exist_ok=True)
J=pd.read_csv("work/muse_linesynth/joint_catalog.csv")
def roman(ra,dec):
    h=ra/15.0; H=int(h); M=int((h-H)*60); S=((h-H)*60-M)*60
    sgn="+" if dec>=0 else "-"; a=abs(dec); D=int(a); m=int((a-D)*60); ss=((a-D)*60-m)*60
    return f"Roman J{H:02d}{M:02d}{S:04.1f}{sgn}{D:02d}{m:02d}{ss:04.1f}"
g18=J[J.group=="wave1_18"]; new7=J[J.group=="prism_new7"]; excl=J[J.group=="wave1_excluded5"]
flag=J[J.group=="prism_flagged_rejected"]
ids=[roman(float(r.ra),float(r.dec)) for r in pd.concat([g18,new7]).itertuples()]
def fmt(x,d=1):
    return "nan" if pd.isna(x) else f"{x:.{d}f}"
def tab18():
    L=["| cid | RA, Dec (deg) | grism nm / flux | prism nm / flux / S/N | offset vs tol | ratio p/g | joint verdict |",
       "|---|---|---|---|---|---|---|"]
    for r in g18.itertuples():
        L.append(f"| {r.cid} | {r.ra:.6f}, {r.dec:+.6f} | {fmt(r.grism_lam,0)} / {fmt(r.grism_flux)} | {fmt(r.prism_lam,0)} / {fmt(r.prism_flux)} / {fmt(r.prism_sn)} | {fmt(r.lam_offset,0)} vs {fmt(r.prism_tol,0)} | {fmt(r.ratio_p_g,2)} | {r.joint_verdict} |")
    return "\n".join(L)
def tabnew():
    L=["| cid | RA, Dec (deg) | prism nm / flux / S/N | wave-1 grism status | joint verdict |",
       "|---|---|---|---|---|"]
    for r in new7.itertuples():
        L.append(f"| {r.cid} | {r.ra:.6f}, {r.dec:+.6f} | {fmt(r.prism_lam,0)} / {fmt(r.prism_flux)} / {fmt(r.prism_sn)} | {r.grism_substatus} | {r.joint_verdict} |")
    return "\n".join(L)
def tabexcl():
    L=[]
    for r in pd.concat([excl,flag]).itertuples():
        sv=r.simbad if isinstance(r.simbad,str) and r.simbad else "no match"
        gl=(f"grism {fmt(r.grism_lam,0)} nm / {fmt(r.grism_flux,0)}e-17" if pd.notna(r.grism_lam) else "no grism stack")
        L.append(f"- **{r.cid}** ({r.joint_verdict}; {r.group}): {gl} (parent: {r.grism_parent}); prism: {r.prism_substatus}. SIMBAD: {r.simbad_status} {sv}. Latent grism [{r.latent_grism}], prism [{r.latent_prism}] (no claim rests on these rows).")
    return "\n".join(L)
series=[]
for r in g18.itertuples():
    if pd.notna(r.prism_flux) and r.prism_sn>=5:
        series.append({"label":f"{r.cid} prism flux at {r.prism_lam:.0f} nm","style":"line","points":[[round(float(r.grism_lam)/1000,3),round(float(r.prism_flux),1)]]})
short="Joint grism+prism verdicts, 32 PFAC line objects: 4 clean confirmations, 1 contradicted, 7 prism-only"
assert len(short)<=120, len(short)
fm={
 "id":ID,
 "name":"Joint grism+prism line synthesis for PFAC emission-line candidates (PR 726 + PR 763)",
 "batch_count":25,
 "short_description":short,
 "claim":("Synthesis of PR 726 (18 PFAC grism emission-line candidates) and PR 763 (prism test: 7 confirmed, 1 refuted, 8 contaminated, 2 indeterminate, plus 7 new prism candidates), under joint rules written 2026-12-12 before combining (all parent verdicts disclosed as already seen). For the 18: 4 CONFIRMED-CLEAN (two-mode, two-epoch features with consistent flux), 3 CONFIRMED with prism/grism ratios 4.3-9.4x, 1 CONTRADICTED by prism, 2 INDETERMINATE, 4 CONTAMINATED in prism yet showing a strong on-trace line, and 4 CONTAMINATED with no prism line. The 7 prism-only candidates are assessed against wave-1 grism tables: 3 were stacked in grism but fail the frozen grism cuts (peaks offset 19-93 nm from the prism wavelength, or contaminated continuum), 4 have no cached grism stack at all. The 5 remaining wave-1 passers excluded in PR 726, the known X-ray source prism_021570, and the rejected artefact prism_052727 are closed out with the same joint labels. Only the joint verdicts and the identifications they strengthen are claimed here; PR 726/763 measurements are cited, not re-claimed."),
 "claim_type":"confirmation","status":"candidate","kind":"emission-line-galaxy-candidates","moving":False,
 "discoverer":"@pmcao, Anna Cao, Alex Cao","discovered_date":"2026-12-12","viewer":"data-plot",
 "images":{
   "cutouts":[{"src":f"findings/assets/{ID}/cut_pfac_004661.webp","label":"pfac_004661 median 2-D prism cut (PR 763, reused): emission knot at the 1210 nm rows on the trace; the joint-clean lead object"}],
   "cutout_label":"Rectified prism cutout from PR 763 (rows = wavelength, columns = cross-dispersion offset; trace at column 20), reused read-only",
   "fov_arcsec":4.5,"scale_label":"Rows span about 180 nm; columns span 41 px (4.5 arcsec)",
   "figure":f"findings/assets/{ID}/fig_joint.webp",
   "figure_caption":"Joint verdicts for the 18 wave-1 grism candidates: prism/grism flux ratio (left, grey band = frozen clean range 0.25-4) and prism peak S/N (right) versus grism wavelength. pfac_035670 (negative prism ratio) and pfac_000014 (no prism coverage) are not plotted on the left."},
 "coords":{"ra_deg":264.0876189112,"dec_deg":73.1209788866,"epoch_mjd":61330.50},
 "identifiers":ids,
 "summary_rows":[
   {"label":"objects tabulated","value":"32 (18 + 5 + 7 + 1 + 1)","dim":"18 wave-1 new candidates, 5 other wave-1 passers excluded in PR 726, 7 new prism candidates from PR 763, prism_021570 (known X-ray), prism_052727 (artefact reject)"},
   {"label":"joint verdicts on the 18","value":"4 clean, 3 discrepant, 1 contradicted, 2 indeterminate, 4 contaminated-lined, 4 contaminated-no-line","dim":"frozen joint rules in attached RULES.md (written 2026-12-12 17:25 UTC before combining; prior exposure disclosed there)"},
   {"label":"prism-only 7 vs grism","value":"0 joint confirmations","dim":"3 with grism stacks failing wave-1 frozen cuts, 4 with no cached grism stack (0-1 coverage rows, none on usable detectors WFI01-03)"},
   {"label":"latent (persistence)","value":"pass wherever run","dim":"grism epoch: 582 pairs 0 hits on the 18; prism epochs: 258 pairs 0 hits on the 18, 88 pairs 0 hits on the 8 knots; NOT-RUN rows flagged in the attached catalog (excluded/rejected objects, no claim)"}],
 "viewer_data":{"export_pill":"Joint grism+prism verdicts for PFAC emission-line candidates",
   "plot":{"mode":"scatter","x_label":"Grism wavelength (micron)","y_label":"Prism line flux (1e-17 erg/s/cm2)","legend_pos":"top-left","series":series}},
 "reproduce":{"command":f"sh findings/code/{ID}/run_all.sh","files":[
   {"path":f"findings/code/{ID}/joint_catalog.csv","label":"Joint catalog: all 32 objects, parent verdicts/fluxes, joint verdicts, tentative identifications with evidence, latent and catalogue status"},
   {"path":f"findings/code/{ID}/RULES.md","label":"Frozen joint rules written 2026-12-12 before combining (prior exposure disclosed)"},
   {"path":f"findings/code/{ID}/final_passers_table_wave1.csv","label":"Parent wave-1 grism table (PR 726, copied read-only)"},
   {"path":f"findings/code/{ID}/confirmation18.csv","label":"Parent wave-2 prism confirmation table (PR 763, win12 primary, copied read-only)"},
   {"path":f"findings/code/{ID}/grism_secondary_sn.csv","label":"Grism companion-line S/N at predicted wavelengths (existing wave-1 stacks, this synthesis)"},
   {"path":f"findings/code/{ID}/minor_tables.txt","label":"Minor tables: joint summary counts, Skydex match summary, catalogue-gap check for prism_052727"},
   {"path":f"findings/code/{ID}/01_explore.py","label":"Pipeline step"},{"path":f"findings/code/{ID}/02_explore2.py","label":"Pipeline step"},
   {"path":f"findings/code/{ID}/03_merge.py","label":"Pipeline step"},{"path":f"findings/code/{ID}/04_catalogue_gap.py","label":"Pipeline step"},
   {"path":f"findings/code/{ID}/05_secondary.py","label":"Pipeline step"},{"path":f"findings/code/{ID}/06_fig.py","label":"Pipeline step"},
   {"path":f"findings/code/{ID}/19_draft.py","label":"Pipeline step"},{"path":f"findings/code/{ID}/30_stage.py","label":"Pipeline step"},
   {"path":f"findings/code/{ID}/run_all.sh","label":"Pipeline step"}]},
 "credit":{"observed_by":"Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1088 CAR-919 (grism) and 1084 CAR-917 PFAC Deep Field (prism/imaging), processed by the Roman Science Operations Center at STScI (MAST)",
   "measured_by":"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products",
   "found_by":"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"},
 "data":{"survey":"Roman Space Telescope WFI commissioning data, programs 1088 and 1084","release":"First public Roman commissioning release; bucket listing of 2026-12-12","usage_rules":"Public, non-proprietary data. This synthesis reuses the parent waves' extracted tables; no new spectra were extracted."},
 "known_check":{"date":"2026-12-12","sources":[
   "Skydex index (code/skydex/match.py, commit c523f901a2761a5a6be10b9abcfbeda3eb9ff22e, 2026-12-12): 10 arcsec cones at all 32 objects give 76 matches in 3 findings - the parents PR 726 and PR 763 at 0.00 arcsec for every object except prism_052727 (no match; it was rejected in PR 763 and never published), plus pfac_036296 at 3.43 arcsec in the T-dwarf table (already noted in PR 726; that object is a wave-1 pixel reject here). Parent matches are expected for a synthesis and are recorded plainly.",
   "SIMBAD Harvard TAP: all 18 (wave 2, control NGC 6543 returned) and the 8 prism knots (wave 2) have 10 arcsec cones with no match except prism_021570 = 1RXS J174235.2+731705 (X-ray). The 5 excluded wave-1 passers were cone-checked in wave 1 (one match: pfac_003398, Gaia DR3 AGN). prism_052727 lacked a check in both waves; it was queried for this synthesis on 2026-12-12 (control NGC 6543 returned): no match within 10 arcsec. It remains rejected as an artefact on its cut, not on catalogue grounds.",
   "DESI PFAC field list (wave-1 table, local position match): no match within 10 arcsec for any of the 32 (computed for this synthesis for the rows waves 1-2 had not covered).",
   "NOT CHECKED: NED and VizieR cones and Euclid NISP grism catalogues (inherited from the parents; the PR 726 live validator NED note for the lead object is a parent record, not a new query here)."],
   "result":"No new catalogue counterpart for any object; the only known-object rows are prism_021570 (X-ray, flagged) and pfac_003398 (Gaia AGN, excluded in wave 1)."},
 "reported_to":"not yet"}
body=f"""
## Evidence
- **Parents.** PR 726 (roman-commissioning-grism-emission-line-candidates) published 18 PFAC grism emission-line candidates (23 frozen-cut passers minus 2 pixel rejects, 1 SIMBAD-known AGN and 2 control-sample objects) from program 1088 grism stacks of 2026-10-17 (wavelength accuracy ~2-4 nm; identification tolerance +-10 nm). PR 763 (roman-commissioning-prism-test-grism-candidates) then tested the 18 in prism (programs 1084+1088; tolerances 17-56 nm): 7 confirmed, 1 refuted, 8 contaminated, 2 indeterminate, and found 7 new prism-only candidates by a frozen search plus localisation vetting. This entry combines those two vetted tables under joint rules frozen in the attached RULES.md (2026-12-12, before any combining code ran; the file discloses that all parent verdicts had already been seen - this is a synthesis, not a blind search). No new spectra were extracted: every flux below is copied from the parent tables (md5s in the attached minor tables), except grism companion-line S/N values recomputed from the existing wave-1 stack files and grism S/N at the prism wavelengths for the 3 prism-new objects that have wave-1 stacks.
- **Cross-match verification.** The 18 share cid and position across waves (max separation 0.0000 arcsec in the merge). A known-separation sanity pair (pfac_004661-pfac_001139) gives 788.3 arcsec, matching the component separations. The four prism_-prefixed new candidates and prism_021570/prism_052727 carry different catalogue ids in wave 1 (pfac_006764, pfac_016935, pfac_027382, pfac_034233, pfac_006131, pfac_021153 respectively) at 0.00 arcsec by position.
- **Latent-image (persistence) test, inherited.** Grism epoch: wave 1 ran all 18 candidates (582 predecessor pairs, 0 hits). Prism epochs: wave 2 ran all 18 (258 pairs, 0 hits) and the 8 localisation knots (88 pairs, 0 hits). The joint catalog flags NOT-RUN where a parent table has no row (the 5 excluded passers in both modes; prism_052727 in prism; grism mode for all prism-new objects) - no joint claim rests on a NOT-RUN row.
- **What changed vs single-mode verdicts.** Of PR 726's 18 "new candidates", only 4 survive as clean two-mode confirmations. 3 drop to confirmed-with-discrepant-flux (feature present in both modes, prism flux 4.3-9.4x grism), 1 is contradicted outright, 2 are indeterminate (one marginal prism peak at 1/27 of the grism flux; one line beyond the prism range), 4 are contaminated in prism by the frozen cmag/continuum cuts while still showing a strong on-trace prism line (S/N 16-41), and 4 are contaminated with no prism line at the expected wavelength (prism S/N -2.1 to 4.4; fluxes at the expected wavelength and blank sigmas are in the attached catalog, e.g. pfac_030258 at 0.9+-3.5e-17 against a grism flux of 95.5e-17).

## Measured
Fluxes in 1e-17 erg/s/cm2. Joint verdicts follow the frozen order in RULES.md (CONTRADICTED > INDETERMINATE > CONTAMINATED-LINED/NOLINE > CONFIRMED-DISCREPANT > CONFIRMED-CLEAN).

{tab18()}

The 7 PR 763 prism candidates assessed against wave-1 grism tables (grism S/N at the prism wavelength is recomputed here from the existing wave-1 stack files where they exist):

{tabnew()}

Closed-out rows (no new claim; full measurements in the attached joint catalog):

{tabexcl()}

## Inferred
- **Identifications.** Prism agreement confirms a feature, not a line id: prism resolution (20-35 nm FWHM) cannot split the [OIII] doublet or [NII]/H-alpha, and the frozen rule therefore keeps identifications at their wave-1 evidence level. Only pfac_032769 carries a stated tentative id with second-line evidence: H-alpha at z~1.55 with the [OIII]5007 companion at the same redshift in the grism stack (S/N 9.2 at 1273 nm, predicted 1277 nm). It is also joint CONFIRMED-CLEAN, so its feature is now two-mode/two-epoch while the id rests on the grism companion. pfac_026233's tentative [OIII] doublet id (grism companion peak at 1364 nm, S/N 24, predicted 1368 nm) is withdrawn because the feature itself is contradicted in prism; pfac_030258's doublet suggestion is not retained (separation ~10 nm, unresolved, and no prism line). The three CONFIRMED-DISCREPANT objects (pfac_001507 ratio 9.4, pfac_001786 ratio 8.0, pfac_001139 ratio 4.3) keep undetermined ids: their prism peaks may blend line plus continuum feature. Every other object is "emission-line candidate, class undetermined" with the single-line H-alpha/[OIII] redshift possibilities listed per object in the attached catalog. No redshift is claimed as measured anywhere in this synthesis.
- **The prism-only 7** remain single-mode candidates exactly as published in PR 763; this synthesis adds only their grism sub-status. None is promoted: pfac_033626 is the closest (grism peak 1750 nm, 19 nm from the prism 1769 nm - inside the 39 nm prism tolerance but outside the +-10 nm grism tolerance, and its grism row fails the frozen cuts on frame count and continuum ratio), pfac_030798 shows no grism feature at the prism wavelength (S/N 0.7 within +-10 nm), pfac_032485's grism stack is bright-neighbour contaminated (cmag 17.9, continuum ratio 79.5) with its peak 93 nm away, and the other four have no cached grism measurement at all.
- **Batch count.** batch_count=25 counts the 18 joint verdicts on wave-1 candidates plus the 7 grism assessments of prism candidates - the objects whose joint status is the new claim here. The 5 excluded passers, prism_021570 and prism_052727 are tabulated for completeness and are not counted or claimed.

## Confidence
Measured (inherited from the parents, cross-checked here): parent fluxes, wavelengths, S/N values, tolerances, latent pair counts and catalogue answers, plus the grism companion-line S/N recomputation attached. Inferred: the joint labels themselves and the statement that CONFIRMED-CLEAN features are the same physical lines in both modes (wavelength offsets -22 to +3 nm against tolerances of 29-43 nm for those four). The CONTAMINATED-LINED label is a frozen-cut outcome: those four lines are present in both modes, and a recalibrated prism continuum cut might confirm them - that recalibration would be post-hoc and is flagged as an open question, not applied.

## Left out
- Objects outside the two parent universes (32 rows): prism search passers failing localisation (1,349 of 1,358 in PR 763) and sources below the parents' magnitude/frame cuts are not re-tabulated.
- Grism detectors outside WFI01-03 and prism detectors outside the validated sets (parent scope, unchanged). A future grism extraction for the 4 GRISM-UNTESTED prism candidates would need frames beyond the wave-1 cache (they have 0-1 cached-frame coverage rows, none usable); it was not attempted here - they are recorded as untested, not as grism non-detections.
- NED/VizieR/Euclid checks (see known_check).

## Open questions
- Do the 4 CONTAMINATED-LINED objects confirm under a continuum-ratio cut recalibrated for extended prism apertures? Their prism line S/N (16-41) and ratios (0.70-1.24) suggest the lines are real; the frozen cut failure is the only barrier.
- Are the 3 discrepant-ratio confirmations blends, detector flux-scale issues, or variable sources? A higher-resolution spectrum would settle fluxes and ids.
- Is pfac_026233 (contradicted) a wave-1 artefact/contaminant that passed vetting, or a strongly variable source? The prism data cannot distinguish these.
- A second grism epoch would test the 7 prism-only candidates directly; in the current release they are grism-untested or below-cuts as tabulated.

## Reproduce
Code and tables are attached; run_all.sh lists the commands in order (explore -> catalogue-gap check -> secondary-line S/N -> merge -> Skydex match -> figure -> this entry -> staging). Inputs are the parent waves' published tables and stack files in the project repository (md5s recorded in minor_tables.txt); no new frame extraction is involved.

## Corrections
None to the measurements of PR 726 or PR 763, which this entry cites as parents. The joint verdicts above supersede the single-mode candidate status of the 18 objects for the purposes of this catalog (in particular pfac_026233 is contradicted and should not be carried forward as a candidate); whether this synthesis is published as a follow-up to PR 726/PR 763 or as a standalone entry is the coordinator's decision.
"""
fm["images"]["figure_caption"]="Joint verdicts for the 18 wave-1 grism candidates: prism/grism flux ratio (left, grey band = frozen clean range 0.25-4) and prism peak S/N (right) versus grism wavelength. pfac_035670 (negative prism ratio) and pfac_000014 (no prism coverage) are not plotted on the left."
text="---\n"+yaml.safe_dump(fm,sort_keys=False,allow_unicode=True,width=1000000)+"---\n"+body
open(os.path.join(SRC,ID+".md"),"w").write(text)
# attachments
shutil.copy("work/muse_grism/final_passers_table.csv",os.path.join(SRC,"attach/final_passers_table_wave1.csv"))
shutil.copy("work/muse_prism/confirmation18.csv",os.path.join(SRC,"attach/confirmation18.csv"))
shutil.copy("work/muse_linesynth/joint_catalog.csv",os.path.join(SRC,"attach/joint_catalog.csv"))
shutil.copy("work/muse_linesynth/grism_secondary_sn.csv",os.path.join(SRC,"attach/grism_secondary_sn.csv"))
shutil.copy("work/muse_linesynth/RULES.md",os.path.join(SRC,"attach/RULES.md"))
for f in ["01_explore.py","02_explore2.py","03_merge.py","04_catalogue_gap.py","05_secondary.py","06_fig.py","19_draft.py","30_stage.py"]:
    shutil.copy(f"code/muse_linesynth/{f}",os.path.join(SRC,"attach",f))
minor=open("work/muse_linesynth/joint_summary.txt").read()+"\n### catalogue_052727.csv\n"+open("work/muse_linesynth/catalogue_052727.csv").read()
minor+="\n### skydex_matches summary\n"
sm=pd.read_csv("work/muse_linesynth/skydex_matches.csv")
minor+=sm.groupby("finding_id").size().to_string()+"\nqueries with no match: prism_052727\n"+"sep=0 rows: "+str(int((sm.sep_arcsec==0).sum()))+" of "+str(len(sm))+"\n"
open(os.path.join(SRC,"attach/minor_tables.txt"),"w").write(minor)
open(os.path.join(SRC,"attach/run_all.sh"),"w").write("#!/bin/sh\nset -e\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_linesynth/01_explore.py\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_linesynth/02_explore2.py\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_linesynth/04_catalogue_gap.py\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_linesynth/05_secondary.py\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_linesynth/03_merge.py\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python code/skydex/match.py --csv work/muse_linesynth/joint_catalog.csv --id-col cid --radius 10 --out work/muse_linesynth/skydex_matches.csv\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_linesynth/06_fig.py\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_linesynth/19_draft.py\n")
# images: fig convert png->webp? keep png (101KB<150KB); staging must copy .png too. cutout copied from PR763 read-only.
from PIL import Image
Image.open("work/muse_linesynth/fig_joint.png").convert("RGB").save(os.path.join(SRC,"fig_joint.webp"),quality=88)
shutil.copy("skydex/muse_prism/roman-commissioning-prism-test-grism-candidates/cut_pfac_004661.webp",os.path.join(SRC,"cut_pfac_004661.webp"))
print("draft written",ID,"short len",len(short),"identifiers",len(ids))
