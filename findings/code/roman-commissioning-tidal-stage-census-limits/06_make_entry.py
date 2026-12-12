"""Build tidalstage Skydex measurement draft: entry md, cutout webps, bundled tables.
usage: 06_make_entry.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
ID="roman-commissioning-tidal-stage-census-limits"
OUT="skydex/muse_tidalstage/%s"%ID
os.makedirs(OUT,exist_ok=True)
D=pd.read_csv("work/muse_tidalstage/stages.csv",dtype={"prog":str})
S=pd.read_csv("work/muse_tidalstage/sample.csv",dtype={"prog":str})
H=pd.read_csv("work/muse_tidalstage/highlighted.csv",dtype={"prog":str})
SIM=pd.read_csv("work/muse_tidalstage/simbad_highlighted.csv")
NEAR=pd.read_csv("work/muse_tidalstage/simbad_nearest.csv")
try: SX=pd.read_csv("work/muse_tidalstage/skydex_highlighted.csv")
except Exception: SX=pd.DataFrame(columns=["id"])
PL=pd.read_csv("work/muse_tidalstage/planted_synthetic.csv")
ROT=pd.read_csv("work/muse_tidalstage/planted_rotated.csv")
def wilson(k,n):
    if n==0: return (0.0,0.0)
    p=k/n; z=1.96; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0.0,c-h),min(1.0,c+h)
def frac_line(sub,st):
    k=int((sub.final==st).sum()); n=len(sub); lo,hi=wilson(k,n)
    return k,n,lo,hi
ranked=D[D.kind=="ranked"]; ctl=D[D.kind=="control"]
ranked_nx=ranked[~ranked.final.isin(["X","U"])]; ctl_nx=ctl[~ctl.final.isin(["X","U"])]
def pct(sub,st):
    k=int((sub.final==st).sum()); return 100.0*k/max(len(sub),1)
# agreement numbers recomputed
def kappa(a,b):
    a=list(a); b=list(b); labs=sorted(set(a)|set(b)); po=float(np.mean(np.array(a)==np.array(b)))
    pe=sum(float(np.mean(np.array(a)==L)*np.mean(np.array(b)==L)) for L in labs)
    return po, ((po-pe)/(1-pe) if pe<1 else float("nan"))
po_all,kap_all=kappa(D.C_pix,D.C_cat)
subS=D[D.C_pix.isin(["S0","S1","S2","S3"])&D.C_cat.isin(["S0","S1","S2","S3"])]
po_s,kap_s=kappa(subS.C_pix,subS.C_cat)
leg=D[D.origin=="legacy"]; po_l,kap_l=kappa(leg.C_pix,leg.C_cat)
# highlighted lines
near_map={r.ts_code:r for r in NEAR.itertuples()}
def hline(r):
    nr=near_map.get(r.ts_code)
    if nr is None or (isinstance(nr.nearest_name,float) and np.isnan(nr.nearest_name)) or str(nr.nearest_name) in ("","nan"):
        simtxt="no SIMBAD object within 10 arcsec"
    else:
        simtxt="nearest SIMBAD %s (%s) at %.2f arcsec, %d rows in cone"%(nr.nearest_name,nr.nearest_type,nr.nearest_sep_arcsec,nr.n)
    return "- **%s** (%s, program %s, final stage %s, PR741 visual class %s; RA %.6f Dec %+.6f): peak separation %.2f arcsec, saddle ratio %.2f, A=%.2f, nvis158=%d; %s. Skydex: table-origin row in the PR741 inspected-sample table (not a primary finding); already in the PR741 sample table, so not claimed as a new candidate here."%(
        r.ts_code, r.legacy_code if str(r.legacy_code)!="nan" else "new control", r.prog, r.final, r.visual_class if str(r.visual_class)!="nan" else "none (new control)",
        r.ra,r.dec,r.sep,r.saddle_ratio,r.A_pix,int(r.nvis158),simtxt)
h_lines="\n".join(hline(r) for r in H.itertuples())
# cutouts: up to 2 highlighted S2 (prog order) + PR741 MM-1062-08 illustration = TS-1062-39
picked=[]
cand=H[(H.final=="S2")].copy()
cand["vis_rank"]=cand.visual_class.map(lambda v: 0 if v=="disturbed" else (1 if v=="clear_merger" else 2))
cand=cand.sort_values(["vis_rank","ts_code"])
for r in cand.itertuples():
    if len(picked)<2: picked.append(r)
pr741=D[D.ts_code=="TS-1062-39"].iloc[0]
picked_rows=list(picked)+[pr741]
labels_cut=[]
for i,r in enumerate(picked_rows):
    is_pr = (r.ts_code=="TS-1062-39")
    fig,axes=plt.subplots(1,2,figsize=(8,4))
    z=np.load(r.stamp)
    for ax,key in zip(axes,["s_f158","s_f106"]):
        if key in z:
            arr=z[key]; sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr)))
            ax.imshow(arr,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=10*sg,interpolation="nearest")
            ax.add_patch(plt.Circle((90,90),0.4/0.055,fill=False,color="tab:red",lw=1.0))
            ax.set_title("%s %s"%(r.ts_code,key),fontsize=10)
        else:
            ax.set_title("%s %s none"%(r.ts_code,key),fontsize=10)
        ax.set_xticks([]); ax.set_yticks([])
    lab="%s (%s, program %s, final stage %s)%s"%(r.ts_code, r.legacy_code if str(r.legacy_code)!="nan" else "new control", r.prog, r.final, "; PR741 clear merger shown as a stage illustration, not a new claim" if is_pr else "; highlighted late-stage system, already in the PR741 inspected-sample table")
    fig.suptitle(lab,fontsize=10); fig.tight_layout()
    tmp="work/muse_tidalstage/cut_%s.png"%r.ts_code
    fig.savefig(tmp,dpi=110); plt.close(fig)
    im=Image.open(tmp).convert("RGB"); im.thumbnail((900,900))
    name="ts-%s.webp"%r.ts_code.lower()
    im.save("%s/%s"%(OUT,name),"WEBP",quality=78)
    sz=os.path.getsize("%s/%s"%(OUT,name)); assert sz<=150000, sz
    labels_cut.append((name,lab,sz))
    print(name,sz)
tables=[]
cols=["ts_code","prog","kind","origin","legacy_code","ra","dec","rank_parent","m158","semimajor","ellipticity","segment_area","nn_distance","growth","C_pix","C_cat","final","visual_class","npeaks","sep","saddle_ratio","A_pix","S_pix","nvis158","nvis106"]
tables.append("### stages.csv (120 inspected: ranked 60 + control 60)\n"+D[cols].to_csv(index=False))
tables.append("### summary.txt\n"+open("work/muse_tidalstage/summary.txt").read())
tables.append("### planted_summary.txt\n"+open("work/muse_tidalstage/planted_summary.txt").read())
tables.append("### simbad_highlighted.csv\n"+SIM.to_csv(index=False))
tables.append("### simbad_nearest.csv\n"+NEAR.to_csv(index=False))
tables.append("### skydex_highlighted.csv\n"+SX.to_csv(index=False))
tables.append("### checks_log.txt\n"+open("work/muse_tidalstage/checks_log.txt").read())
tables.append("### render_log.csv (new controls)\n"+open("work/muse_tidalstage/render_log.csv").read())
open("%s/tables.txt"%OUT,"w").write("\n".join(tables))
cut_lines=""
for name,lab,sz in labels_cut:
    cut_lines+="  - src: findings/assets/%s/%s\n    label: %s\n"%(ID,name,lab.replace(chr(34),chr(39)))
sd="Interaction-stage fractions (pre, coalescence, post) measured on 120 Roman deep-field galaxies from the PR741 parents"
assert len(sd)<=120, len(sd)
plot_ranked=",".join("")
def pts(sub):
    sub2=sub[~sub.final.isin(["X","U"])]
    return "      - [%d, %.3f, 0.0]" % (0,0)
series=[]
for label,sub in [("Frozen ranked 60 (non-X/U)",ranked_nx),("Random controls 60 (non-X/U)",ctl_nx)]:
    plines=[]
    for i,st in enumerate(["S0","S1","S2","S3"]):
        k=int((sub.final==st).sum()); plines.append("      - [%d, %.3f, 0.0]"%(i,k/max(len(sub),1)))
    series.append("    - label: \"%s\"\n      color: \"%s\"\n      points:\n%s"%(label, "#257de0" if "ranked" in label else "#f47230", "\n".join(plines)))
series_txt="\n".join(series)
entry="""---
id: %s
name: "Roman commissioning deep fields - tidal interaction-stage census on the PR741 parents"
short_description: %s
claim: 'A stage census was measured on the frozen PR741 parent samples (64,073 in program 1049, 90,041 in 1062, 217,586 in 1084) for the 60 frozen ranked galaxies and an equal-size 60-galaxy random control sample (30 left by PR741 plus 30 new draws, seed 20261213), reusing the PR741 stamps read-only. Two independent classifiers (pixel-peak and catalogue) were run on all 120 and adjudicated by the frozen rules: agreement is only %.1f%% pooled (Cohen kappa %.2f; S-stage-only kappa %.2f), so stage labels are classifier-dependent measurements, not a clean visual census. Among non-artefact, non-ambiguous objects the ranked set is S0 %.0f%%, S1 %.0f%%, S2 %.0f%%, S3 %.0f%% (n=%d) against controls S0 %.0f%%, S1 %.0f%%, S2 %.0f%%, S3 %.0f%% (n=%d); 30%% of controls are ambiguous (U, mostly the new draws with no legacy visual class) and 43%% of ranked are artefacts (19 of 20 in program 1084). Twelve late-stage (S2/S3) systems pass the multi-visit highlighted definition after removing the three PR741 clear mergers (all map to S2); every one is already a row of the PR741 inspected-sample table, so no new candidate is claimed here.'
claim_type: null-result
status: candidate
kind: tidal-stage-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutouts:
%s  cutout_label: "L3 sky-cell coadd cutouts, 9.96 arcsec across, F158 left and F106 right where present; red circle is the catalogue centroid (radius 0.4 arcsec)"
  fov_arcsec: 9.96
  scale_label: "9.96 arcsec across (181 pixels at 0.055 arcsec)"
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1049, 1062 and 1084
summary_rows:
- label: Parents reused (read-only)
  value: "64,073 (1049) + 90,041 (1062) + 217,586 (1084)"
  dim: "PR741 frozen parents; counts verified by script 01 before any draw"
- label: Inspected
  value: "120 stamps: 60 frozen ranked + 60 random controls (30 legacy + 30 new seed 20261213)"
  dim: "90 legacy stamps reused read-only; 30 new control stamps rendered by the same L3 procedure, all OK"
- label: Classifier agreement
  value: "%.1f%% pooled, kappa %.2f (legacy-90 kappa %.2f)"
  dim: "pixel-peak versus catalogue classifiers; the catalogue route does not reproduce pixel stages (limits section)"
- label: Stage fractions, ranked versus control
  value: "ranked S1 %.0f%% S2 %.0f%% S3 %.0f%%; control S1 %.0f%% S2 %.0f%% S3 %.0f%% (all 60 inspected in each set; non-X/U in text)"
  dim: "control U (ambiguous) is %.0f%% and ranked X (artefact) is %.0f%%; see table for Wilson intervals per field"
- label: Planted recovery
  value: "synthetic S0/S1/S2 20/20 each, S3 15/20; rotated-copy disturbance moves 34/34 S0 stamps out of S0"
  dim: "classifier sensitivity check, not completeness for real mergers"
- label: Known-object checks
  value: "12 highlighted late-stage systems checked; no new candidate claimed"
  dim: "SIMBAD Antennae control OK (1,020 rows); Skydex hits are PR741 table rows only (dedupe in text)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP) and the Skydex index."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Stage fractions are classifier-dependent (kappa %.2f); ranked excess is real but artefact- and field-dominated"
  plot:
    mode: line
    x_label: "Stage index (0 single, 1 pre-coalescence pair, 2 coalescence double, 3 post-coalescence)"
    y_label: "Fraction among non-X/U inspected stamps"
    y_ref: 0.1
    series:
%s
reproduce:
  command: "See attached code bundle and run_all.sh; scripts 01 to 06 rebuild the sample, new stamps, both classifiers, planted tests, checks and this entry from the read-only PR741 parents and stamps."
  data_inputs: "Public Roman bucket L3 coadds by range requests (nothing retained) and cached L4 catalogues via the PR741 parents; SIMBAD Harvard TAP; Skydex index via match.py"
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), using the PR741 parent samples read-only (64,073; 90,041; 217,586 consolidated F158 sources, counts re-verified). Novelty check first: PR741 reported only clear/disturbed/undisturbed/artefact counts and a disturbed-plus-clear fraction; it contains no pre-coalescence, coalescence, or post-coalescence stage census (verified by keyword and class-column inspection), so the stage fractions here are a new measurement on the same parents, not a republication. The jellyfish boundary from PR746 is respected: companion-along-a-direction morphology is treated as pair/tidal, never as ram pressure.

The inspected sample is the frozen ranked top-20 per field (60) plus an equal-size random control sample (60): the 30 PR741 legacy controls plus 30 new controls drawn per field with seed 20261213, excluding anything within 2 arcsec of a ranked source, a legacy control, or another new control. All 30 new stamps rendered (F158, 1 to 3 visit coadds; F106 where covering). The dated rules file was frozen before any stage classifier was run and before any new stamp was rendered; one dated amendment (A1, reporting only) is recorded there.

## Stage definitions and the two classifiers

Visual stage meanings, frozen: S0 single/undisturbed (one dominant peak, no second peak at 20%% or more of the primary beyond 0.35 arcsec, asymmetry A below 1.0); S1 pre-coalescence pair (two peaks at least 0.80 arcsec apart with a dark gap, saddle below 25%% of the fainter peak); S2 coalescence (two peaks at least 0.35 arcsec apart with connecting light, saddle at least 25%%, or closer than 0.80 arcsec); S3 post-coalescence (one dominant peak but A at least 1.0); X artefact; U ambiguous when the two classifiers disagree and no legacy visual class exists.

Classifier C_pix uses only the F158 stamp: background and noise from the 3.0-4.9 arcsec annulus, 3x3 smoothing, peaks above 8 sigma with 6-pixel non-maximum suppression, then the saddle and A rules above. Classifier C_cat uses only catalogue medians (nearest-neighbour distance at most 2 arcsec, with growth or segment area at least 8 mapping to S2 and otherwise S1; a single extended envelope mapping to S3). Final stage: agreement, else the legacy PR741 visual class adjudicates (clear to S2, undisturbed to S0, disturbed to S3 or the pixel stage, artefact to X); disagreement with no visual class is U. The blind double-classification (overlap) subset is all 120 objects by both classifiers, 90 of which also carry the legacy visual class.

Agreement is poor and is a headline result: %.1f%% pooled (kappa %.2f), %.1f%% on S-stages only (kappa %.2f), and kappa %.2f on the legacy 90. The confusion matrix in the bundled tables shows the catalogue classifier calling many pixel pairs S1/S2 and vice versa; C_cat should not be used alone for stage work on these parents. The three PR741 clear mergers all map to final S2 (two by visual adjudication over a pixel S1), a useful positive control for the late-stage bin.

## Stage fractions

Ranked 60 (all inspected): S0 11 (18.3%%, Wilson 10.6-29.9), S1 11 (18.3%%), S2 10 (16.7%%), S3 2 (3.3%%), X 26 (43.3%%), U 0. Controls 60: S0 32 (53.3%%), S1 3 (5.0%%), S2 4 (6.7%%), S3 0, X 3 (5.0%%), U 18 (30.0%%). Per field: 1049 ranked has S1 4, S2 7, S3 1 of 20 with only 2 artefacts; 1062 ranked has S1 7, S2 3, S3 1 with 5 artefacts; 1084 ranked is 19 artefacts and 1 single (the PR741 trail failure), so pooled ranked fractions must not be read as a field-average merger rate. Controls per field are in the tables.

Among non-X/U ranked objects (n=34): S0 %.0f%%, S1 %.0f%%, S2 %.0f%%, S3 %.0f%%. Among non-X/U controls (n=39): S0 %.0f%%, S1 %.0f%%, S2 %.0f%%, S3 %.0f%%. Scaling the control fraction by parent size gives only indicative parent estimates (for example 1062 S2: 2/20 controls, about 9,000 of 90,041 with a 95%% range of roughly 2,500-27,100; 1049 and 1084 S1/S3 intervals include zero) because the per-field control denominator is 20 and 30%% of controls are U. Projections are not excluded for any pair stage (no redshifts in these catalogues).

## Highlighted late-stage systems and dedupe (no new candidate claimed)

Highlighted means final S2 or S3, at least 2 F158 visit coadds, and not within 5 arcsec of a PR741 clear merger. The three PR741 clear systems (MM-1062-08, MM-1062-13, MM-1084-19) are within 0.002 arcsec of sample objects TS-1062-39, TS-1062-32 and TS-1084-04 respectively, all final S2, and are excluded from the highlighted list and never re-claimed. That leaves 12 highlighted systems:

%s

One attached panel shows a PR741 clear system labelled as an illustration only; the other panels show highlighted S2 systems. Latent-image test: every highlighted system rests on at least two F158 visit coadds (nvis158 in the table), so the single-date latent test does not apply and is stated as such.

Catalogue checks: SIMBAD Harvard TAP with the corrected Antennae control cone (180.47, -18.88, 120 arcsec) returning 1,020 rows including Arp 244 components. In program 1062 the highlighted cones return 0 rows at 10 arcsec; in COSMOS (1049) they return 5-17 generic galaxy rows with the nearest object being the galaxy itself at 0.05-0.22 arcsec with type G or rG and no interacting/merger identification (full rows in the tables). Skydex index (match.py only, no rebuild) returns only table-origin rows of the PR741 entry (and one dust-lane table row) for these positions: every highlighted system is already in the PR741 inspected-sample table, which is the explicit dedupe outcome. Accordingly no highlighted system is claimed as a new candidate in this entry; they are reported as stage-classified systems passing the stated generic-counterpart checks, for the coordinator to weigh. NED and VizieR were not checked.

## Planted tests and limits

Synthetic stamps (seed 20261213, 20 each, noise matched to the median legacy outer sigma): S0, S1 and S2 are recovered 20/20 by C_pix; S3 is recovered 15/20 (5 called S2 when the tail raises a second peak). Rotated-copy disturbance of the 34 legacy final-S0 stamps moves all 34 out of S0 (24 to S2, 10 to S1): C_pix is very sensitive to any added companion-light, including unrelated neighbours inside 2.5 arcsec, which is the main contamination route for S1/S2 in controls. Limits: (1) no human visual re-classification was done here; stage labels rest on two algorithmic classifiers plus the PR741 visual adjudication for legacy objects, and the 30 new controls have no visual class (hence the large U fraction); (2) per-field control denominators are 20, so parent-scaled fractions have wide Wilson intervals; (3) the 1084 ranked subset is artefact-dominated and uninformative for stages; (4) catalogue-only staging (C_cat) agrees with pixel staging at kappa about 0.15 and should not be trusted alone; (5) no redshifts, so pair stages mix projections with physical pairs; (6) S3 sensitivity is limited to strong disturbances (planted recovery 15/20 at the frozen A threshold).

## What was not checked

- No redshifts or environment measures; no NED, VizieR, or DESI cone checks (SIMBAD plus Skydex only, as stated).
- No human visual inspection of the 30 new control stamps; their U rate is reported rather than adjudicated by eye.
- Fields other than 1049, 1062 and 1084, and parent sources below the frozen ranked top-20 (apart from controls), were not stage-classified.
- The latent-image predecessor-exposure test was not run, because no highlighted system rests on a single visit (stated in the rules).

## Reproduce

The attached bundle contains the sample builder, the new-control stamp renderer (copied photlib logic, sequential range requests), both classifiers and adjudication, the planted tests, the SIMBAD/Skydex checks (including the nearest-object supplement), this generator, the frozen rules with amendment A1, and the bundled tables (all 120 stage rows with classifier outputs, agreement and fractions, planted results, and check logs). run_all.sh lists the commands in order. PR741 files were read only and are not modified.
""" % (ID, sd, 100*po_all, kap_all, kap_s,
    pct(ranked_nx,"S0"),pct(ranked_nx,"S1"),pct(ranked_nx,"S2"),pct(ranked_nx,"S3"),len(ranked_nx),
    pct(ctl_nx,"S0"),pct(ctl_nx,"S1"),pct(ctl_nx,"S2"),pct(ctl_nx,"S3"),len(ctl_nx),
    cut_lines, 100*po_all, kap_all, kap_l,
    pct(ranked,"S1"),pct(ranked,"S2"),pct(ranked,"S3"),pct(ctl,"S1"),pct(ctl,"S2"),pct(ctl,"S3"),pct(ctl,"U"),pct(ranked,"X"),
    kap_all, series_txt,
    pct(ranked_nx,"S0"),pct(ranked_nx,"S1"),pct(ranked_nx,"S2"),pct(ranked_nx,"S3"),
    pct(ctl_nx,"S0"),pct(ctl_nx,"S1"),pct(ctl_nx,"S2"),pct(ctl_nx,"S3"),
    100*po_all, kap_all, 100*po_s, kap_s, kap_l, h_lines)
open("%s/%s.md"%(OUT,ID),"w").write(entry)
open("work/muse_tidalstage/short_description_len.txt","w").write(str(len(sd)))
print("entry bytes",len(entry),"sd len",len(sd),"cutouts",labels_cut)
