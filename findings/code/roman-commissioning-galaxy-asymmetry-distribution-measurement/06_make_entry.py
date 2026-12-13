"""Build galasym Skydex measurement draft: entry md, figure + cutout webps, bundled tables.
usage: 06_make_entry.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
ID="roman-commissioning-galaxy-asymmetry-distribution-measurement"
OUT=f"skydex/muse_galasym/{ID}"; os.makedirs(OUT,exist_ok=True)
M=pd.read_csv("work/muse_galasym/measure.csv",dtype={"prog":str})
ok=M[(M.status=="OK")&np.isfinite(M.A)].copy()
SUM=open("work/muse_galasym/summary.txt").read()
CTL=open("work/muse_galasym/controls.txt").read()
SYN=open("work/muse_galasym/synthetics_summary.txt").read()
SYN_D=pd.read_csv("work/muse_galasym/synthetics.csv")
CTL_D=pd.read_csv("work/muse_galasym/controls.csv")
SX=pd.read_csv("work/muse_galasym/skydex_topA.csv") if os.path.exists("work/muse_galasym/skydex_topA.csv") else pd.DataFrame()
def wilson(k,n):
    if n==0: return (0.0,0.0)
    p=k/n; z=1.96; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0.0,c-h),min(1.0,c+h)
def frac(sub,t=0.50):
    k=int((sub.A>=t).sum()); n=len(sub); lo,hi=wilson(k,n); return k,n,float(lo),float(hi)
def spearman(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); m=np.isfinite(x)&np.isfinite(y)
    if int(m.sum())<3: return float("nan")
    return float(np.corrcoef(pd.Series(x[m]).rank(),pd.Series(y[m]).rank())[0,1])
nmeas=len(ok); nattempt=len(M)
pool_k,pool_n,pool_lo,pool_hi=frac(ok)
per={}
for prog in ["1049","1062","1084"]:
    per[prog]=frac(ok[ok.prog==prog])
med_pool=float(ok.A.median())
sp_mag=spearman(ok.m158,ok.A); sp_r50=spearman(ok.r50,ok.A)
sym=SYN_D[SYN_D.kind=="sym"]; a30=SYN_D[SYN_D.kind=="asym0.30"]; a60=SYN_D[SYN_D.kind=="asym0.60"]
def rec(sub,t=0.50):
    return int((sub.A>=t).sum()),len(sub)
sk,sn=rec(sym); k30,n30=rec(a30); k60,n60=rec(a60)
# top examples + median example cutouts
top=ok.sort_values("A",ascending=False).head(3)
medrow=ok.iloc[int(np.argsort(ok.A.values)[len(ok)//2])]
picked=list(top.itertuples())+[medrow]
cut_lines=""; cut_names=[]
for r in picked:
    tag="highest-A" if r.code in [t.code for t in top.itertuples()] and r.code!=medrow.code else "median-A"
    fig,ax=plt.subplots(figsize=(4.2,4.0))
    z=np.load(f"work/muse_galasym/stamps/{r.code}.npz"); arr=z["s_f158"]
    sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr)))
    ax.imshow(arr,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=12*sg,interpolation="nearest")
    circ=plt.Circle((90,90),float(r.r_A)/0.055,fill=False,color="tab:red",lw=1.2); ax.add_patch(circ)
    ax.set_title(f"{r.code} F158 A={float(r.A):.2f} rA={float(r.r_A):.2f} arcsec",fontsize=10)
    ax.set_xticks([]); ax.set_yticks([])
    lab=f"{r.code} (program {r.prog}, {tag} example; RA {float(r.ra):.6f} Dec {float(r.dec):+.6f}, m158 {float(r.m158):.2f}, A={float(r.A):.3f}); illustration only, no candidate claimed"
    fig.suptitle(f"{r.code} {tag} example",fontsize=9); fig.tight_layout()
    tmp=f"work/muse_galasym/cut_{r.code}.png"; fig.savefig(tmp,dpi=110); plt.close(fig)
    im=Image.open(tmp).convert("RGB"); im.thumbnail((760,760))
    name=f"ga-{r.code.lower()}.webp"; im.save(f"{OUT}/{name}","WEBP",quality=78)
    sz=os.path.getsize(f"{OUT}/{name}"); assert sz<=150000,(name,sz)
    cut_lines+=f"  - src: findings/assets/{ID}/{name}\n    label: {lab.replace(chr(34),chr(39))}\n"
    cut_names.append(name); print(name,sz)
# figure webp from fig1
im=Image.open("work/muse_galasym/figs/fig_A_histograms.png").convert("RGB"); im.thumbnail((1150,1150))
im.save(f"{OUT}/figure.webp","WEBP",quality=80); fsz=os.path.getsize(f"{OUT}/figure.webp"); assert fsz<=150000,fsz
print("figure.webp",fsz)
# second figure asset (A vs mag/size/threshold) also staged as cutout-style image? keep as figure2 in assets via images.cutouts? Use only main figure in entry; bundle fig2 file in code dir as png would violate <=500KB? png likely <500KB but stage script copies only listed files; include fig2 webp as extra cutout entry.
im2=Image.open("work/muse_galasym/figs/fig_A_vs_mag_size_threshold.png").convert("RGB"); im2.thumbnail((1150,1150))
im2.save(f"{OUT}/figure2-arrays.webp","WEBP",quality=80); f2sz=os.path.getsize(f"{OUT}/figure2-arrays.webp"); assert f2sz<=150000,f2sz
print("figure2",f2sz)
im3=Image.open("work/muse_galasym/figs/fig_synthetics.png").convert("RGB"); im3.thumbnail((1150,1150))
im3.save(f"{OUT}/figure3-synthetics.webp","WEBP",quality=80); f3sz=os.path.getsize(f"{OUT}/figure3-synthetics.webp"); assert f3sz<=150000,f3sz
print("figure3",f3sz)
# viewer series: fraction vs threshold at frozen thresholds
series=[]
colmap={"1049":"#257de0","1062":"#f47230","1084":"#2ca02c"}
for prog in ["1049","1062","1084"]:
    sub=ok[ok.prog==prog]; pts=[]
    for t in [0.35,0.50,0.75,1.0]:
        pts.append(f"      - [{t:.2f}, {float((sub.A>=t).mean()) if len(sub) else 0.0:.3f}, 0.0]")
    series.append("    - label: \"Program %s (n=%d)\"\n      color: \"%s\"\n      points:\n%s"%(prog,len(sub),colmap[prog],"\n".join(pts)))
series_txt="\n".join(series)
# top-A lines for entry
sx_lines="Skydex index check (match.py, 10 arcsec) on the 10 highest-A examples: see tables.txt (skydex_topA.csv)."
try:
    sx=pd.read_csv("work/muse_galasym/skydex_topA.csv")
    if len(sx)==0: sx_lines="Skydex index check (match.py, 10 arcsec) on the 10 highest-A examples: no matches returned (see tables.txt)."
    else: sx_lines=f"Skydex index check (match.py, 10 arcsec) on the 10 highest-A examples: {len(sx)} row(s) returned (see tables.txt for ids)."
except Exception as e:
    sx_lines="Skydex index check on the highest-A examples: not checked (match failed; see tables.txt)."
nv_counts=ok.nvis158.value_counts().sort_index().to_dict()
abkg_big=int((M.A_bkg>0.5).sum())
amin_row=ok.loc[ok.A.idxmin()]
def rec_r50(kind,r50v):
    ss=SYN_D[(SYN_D.kind==kind)&(SYN_D.r50in==r50v)]; return int((ss.A>=0.50).sum()),len(ss)
tables=[]
tables.append("### measure.csv (144 attempted; A, A_raw, A_bkg, r_A, centroid offset, nvis158)\n"+M.to_csv(index=False))
tables.append("### summary.txt\n"+SUM)
tables.append("### controls.txt (rotated/mirrored invariance)\n"+CTL)
tables.append("### controls.csv\n"+CTL_D.to_csv(index=False))
tables.append("### synthetics_summary.txt\n"+SYN)
tables.append("### synthetics.csv (180 synthetic stamps through the identical A code)\n"+SYN_D.to_csv(index=False))
if os.path.exists("work/muse_galasym/skydex_topA.csv"):
    tables.append("### skydex_topA.csv\n"+pd.read_csv("work/muse_galasym/skydex_topA.csv").to_csv(index=False))
if os.path.exists("work/muse_galasym/pr741_overlap.txt"):
    tables.append("### pr741_overlap.txt\n"+open("work/muse_galasym/pr741_overlap.txt").read())
tables.append("### eligible_counts.json\n"+open("work/muse_galasym/eligible_counts.json").read())
open(f"{OUT}/tables.txt","w").write("\n".join(tables))
sd="CAS-type A distribution for 144 bright extended galaxies in Roman fields 1049/1062/1084"
assert len(sd)<=120,len(sd)
claim=(f"A CAS-type asymmetry index A (180-degree rotation comparison, size-adaptive aperture, centroid minimisation, "
 f"background/masked-noise correction; RULES.md frozen 2026-12-13 before any real A) was measured on a stratified random "
 f"sample of bright extended F158 galaxies (18<=m158<=23, semimajor and r50 >=0.20 arcsec, nearest catalogue neighbour >=3 arcsec; "
 f"12 per magnitude stratum per field, {nmeas} measurable of 144 attempted) in Roman commissioning programs 1049, 1062 and 1084. "
 f"Pooled median A is {med_pool:.3f}; at the frozen threshold A>=0.50 the disturbed fraction is {pool_k}/{pool_n} = {100*pool_k/max(pool_n,1):.1f}% "
 f"(Wilson 95% {100*pool_lo:.1f}-{100*pool_hi:.1f}%), with per-field fractions 1049 {per['1049'][0]}/{per['1049'][1]}, 1062 {per['1062'][0]}/{per['1062'][1]}, "
 f"1084 {per['1084'][0]}/{per['1084'][1]} (see tables for thresholds 0.35/0.75/1.0 and eligible-population-weighted values). "
 f"Spearman A-magnitude {sp_mag:+.2f} and A-r50 {sp_r50:+.2f} pooled. Rotated stamps return the same A by construction "
 f"(max |delta A| {float(CTL_D.d_rot.max()):.2e}). Synthetic symmetric stamps pass A>=0.50 at {sk}/{sn}; asymmetric synthetics with a "
 f"0.30-flux companion at 0.9 arcsec recover {k30}/{n30} and with a 0.60-flux companion {k60}/{n60}, so the fraction is a statistic-defined "
 f"disturbed fraction for this eligible sample, not a merger rate. No new candidate is claimed.")
entry=f"""---
id: {ID}
name: "Roman commissioning deep fields - galaxy CAS-type asymmetry distribution measurement"
short_description: {sd}
claim: {claim}
claim_type: measurement
status: candidate
kind: galaxy-asymmetry-distribution-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutouts:
{cut_lines}  - src: findings/assets/{ID}/figure2-arrays.webp
    label: "Disturbed fraction vs A threshold (left), A vs F158 magnitude (centre) and A vs catalogue r50 (right), per program; red line is the frozen threshold 0.50"
  - src: findings/assets/{ID}/figure3-synthetics.webp
    label: "Synthetic symmetric (null), ratio-0.30 and ratio-0.60 asymmetric stamps through the identical A code; red line is 0.50"
  cutout_label: "L3 sky-cell coadd cutouts, 9.96 arcsec across, F158; red circle is the A aperture (radius r_A, size-adaptive, 0.75-2.0 arcsec)"
  fov_arcsec: 9.96
  scale_label: "9.96 arcsec across (181 pixels at 0.055 arcsec)"
  figure: findings/assets/{ID}/figure.webp
  figure_caption: "CAS-type A distributions per program for the 144-galaxy stratified sample (measurable n shown per panel); dashed lines at 0.35/0.75/1.0 and solid red at the frozen primary threshold 0.50. A is background-corrected; see the second attached figure for fraction-vs-threshold and A vs magnitude/size."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1049, 1062 and 1084
summary_rows:
- label: Sample
  value: "{nattempt} attempted, {nmeas} measurable (12 per mag stratum per field)"
  dim: "PR741 parents read-only, extra cuts m158<=23, semimajor/r50>=0.20 arcsec, nn>=3 arcsec; seed 20261215 in RULES.md"
- label: Pooled A
  value: "median {med_pool:.3f}; A>=0.50 {pool_k}/{pool_n} ({100*pool_k/max(pool_n,1):.1f}%, Wilson95 {100*pool_lo:.1f}-{100*pool_hi:.1f}%)"
  dim: "per-field counts in claim and tables; thresholds 0.35/0.75/1.0 also tabulated"
- label: A vs magnitude / size
  value: "Spearman A-mag {sp_mag:+.2f}, A-r50 {sp_r50:+.2f} (pooled)"
  dim: "per-field and per-bin values in tables.txt"
- label: Rotated-stamp control
  value: "max |A - A_rot180| = {float(CTL_D.d_rot.max()):.2e}"
  dim: "same A by construction (code sanity check, not a false-positive control)"
- label: Synthetic recovery at A>=0.50
  value: "symmetric {sk}/{sn} pass; asym 0.30 {k30}/{n30}; asym 0.60 {k60}/{n60}"
  dim: "identical A code on model stamps only; not a real-merger completeness"
- label: Known-object / candidate status
  value: "no new candidate claimed"
  dim: "{sx_lines} Highest-A stamps are illustrations only."
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Skydex index via code/skydex/match.py."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "A>=0.50 disturbed fraction is statistic-defined for the eligible sample; synthetic recovery bounds what it can mean"
  plot:
    mode: line
    x_label: "A threshold"
    y_label: "Fraction of measurable galaxies with A >= threshold"
    y_ref: 0.1
    series:
{series_txt}
reproduce:
  command: "See attached code bundle and run_all.sh; 01_sample.py builds the frozen stratified sample from the PR741 parents (read-only), 02_stamps_measure.py renders F158 stamps and measures A with asym.py, 03_controls.py runs rotated/mirrored controls, 04_synthetics.py runs synthetic null/recovery, 05_summary_figs.py tabulates and plots, 05b_checks.py runs the Skydex check, 06_make_entry.py builds this entry. photlib.py is the copied range-request L3 reader."
  data_inputs: "Public Roman bucket L3 coadds by range requests (nothing retained except stamp npz in the work folder) and cached L4 catalogues via the PR741 parents (work/muse_mergers/parent_*.parquet, read-only); Skydex index via match.py"
---

## What was measured

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC). The dated rules file (RULES.md, frozen 2026-12-13 before any real A was computed, attached) defines the parent, cuts, aperture, centroid search, background correction, thresholds and controls. Novelty gate first: the merging-galaxy entry PR741 measured A only as characterisation on its 90 top-ranked/control stamps (explicitly not as evidence), the tidal-stage census PR911 used A>=1.0 only to split S3 from S0 on the same 120 stamps, the jellyfish entry used a directional wedge for cluster tails, and the ring entry is a categorical search. None reports an A distribution vs magnitude/size on a systematic bright-extended sample with a frozen disturbed threshold and synthetic recovery, which is the measurement here. The eligible sample (m158<=23, semimajor and r50 >=0.20 arcsec, catalogue nearest neighbour >=3 arcsec so no neighbour centre sits inside the maximum 2.0 arcsec A aperture) is stratified-drawn 12 per magnitude stratum per field (seed 20261215); close-pair systems inside 3 arcsec are excluded by design, so all fractions below are for this eligible population (parent eligible counts per field are in the tables, and eligible-population-weighted fractions are tabulated there).

## A definition

Stamps are 181x181 px F158 L3 coadds (up to 3 visits, inverse-variance combined). Background is the median of the 3.0-4.9 arcsec annulus, subtracted. The aperture radius is size-adaptive, r_A = clip(3*r50, 0.75, 2.0) arcsec. The rotation centre is searched over integer offsets +-3 px by +-3 px about the catalogue pixel and the centre minimising A_raw is used (ties by smallest offset). A_raw = sum|Iclip - Iclip180| / sum(Iclip) over the aperture (both pixels of a pair finite; negatives clipped after background subtraction, as in the earlier PR741 characterisation). The masked-noise/background term A_bkg is the median, over 8 offset apertures at +-3.2 arcsec and (+-2.3,+-2.3) arcsec, of sum|Bclip - Bclip180| divided by the galaxy denominator; A = A_raw - A_bkg. The primary frozen disturbed threshold is A>=0.50, with 0.35/0.75/1.0 reported as sensitivity. A is a morphology statistic: A>=0.50 is called disturbed here, not a proven merger.

## Results

{nmeas} of {nattempt} attempted stamps are measurable (coverage>=0.80 in the A aperture; failures are tabulated in measure.csv). Pooled median A is {med_pool:.3f} (p10-p90 in tables). At A>=0.50: pooled {pool_k}/{pool_n} = {100*pool_k/max(pool_n,1):.1f}% (Wilson 95% {100*pool_lo:.1f}-{100*pool_hi:.1f}%); 1049 {per['1049'][0]}/{per['1049'][1]}, 1062 {per['1062'][0]}/{per['1062'][1]}, 1084 {per['1084'][0]}/{per['1084'][1]}. Fractions at 0.35, 0.75 and 1.0, per-field and per-magnitude-stratum fractions, size-bin fractions, percentiles of A, A_raw and A_bkg, and eligible-population-weighted fractions are all in the attached tables (summary.txt) and the attached fraction-vs-threshold figure. Spearman correlations (pooled) are A-magnitude {sp_mag:+.2f} and A-r50 {sp_r50:+.2f}; per-field values are tabulated. nvis158 per stamp is in measure.csv (measurable stamps: {nv_counts.get(3,0)} with 3 visits, {nv_counts.get(2,0)} with 2, {nv_counts.get(1,0)} with 1); the distribution rests mainly on multi-visit coadds and no candidate is claimed from any stamp, so no latent-image candidate test applies to this distribution measurement. The single one-visit stamp happens to be the second-highest A example (GA-1062-01) and is attached as an illustration only, with that status stated here.

## Controls and synthetics

Rotated stamps (180 deg) must give the same A by construction: the statistic compares a stamp with its 180-deg rotation and the centroid search and offset-aperture set are symmetric about the centre. The recomputation on every measurable stamp gives max |A - A_rot180| = {float(CTL_D.d_rot.max()):.2e} (mirrored stamps in tables.txt), verifying the code; this is a sanity check, not a false-positive control. Synthetic stamps through the identical A code (180 stamps: symmetric elliptical Gaussians, and the same models plus a companion of flux ratio 0.30 or 0.60 at 0.9 arcsec separation, at two flux levels, noise at the median real-stamp annulus sigma): symmetric pass A>=0.50 at {sk}/{sn}, ratio-0.30 recover {k30}/{n30}, ratio-0.60 recover {k60}/{n60} (full vs-threshold table in synthetics_summary.txt). The synthetic false-pass and recovery rates bound the meaning of the real fraction: the A>=0.50 fraction counts galaxies whose light is asymmetric at the level these models probe, and neither completeness for real mergers nor a merger rate is claimed.

## Limits and checks

{sx_lines} The three highest-A and one median-A stamps are attached as illustrations only; no candidate is claimed from A alone, and an A>=0.50 galaxy may be a merger, a clumpy disk, a blend residual, or an artefact in the coadd. The nn>=3 arcsec eligibility cut removes the closest pairs (which are handled categorically in PR741/PR911), the aperture adapts to catalogue r50 (so A for very large galaxies is truncated at 2.0 arcsec), and 1084 includes the trail-affected field noted in PR741 (its per-field fraction should be read with that in mind). A_bkg exceeds 0.5 for {abkg_big} of 144 stamps and the most negative A is {float(amin_row.A):.2f} ({amin_row.code}), because in crowded fields an offset background aperture can land on a neighbouring source while the galaxy denominator is small; A_raw percentiles are tabulated alongside A so this tail is visible. Synthetic recovery depends strongly on assigned r50 through the frozen aperture rule (ratio-0.60 models at A>=0.50: r50=0.25 arcsec {rec_r50('asym0.60',0.25)[0]}/{rec_r50('asym0.60',0.25)[1]}, r50=0.40 arcsec {rec_r50('asym0.60',0.40)[0]}/{rec_r50('asym0.60',0.40)[1]}, r50=0.60 arcsec {rec_r50('asym0.60',0.60)[0]}/{rec_r50('asym0.60',0.60)[1]}; at r50=0.25 arcsec the 0.9 arcsec companion lies mostly outside r_A=0.75 arcsec). SIMBAD and other external known-object checks were not run for the sample because no new candidate is claimed; that is recorded here as not checked for the sample as a whole, with only the Skydex-index check above on the highest-A examples.

"""
open(f"{OUT}/{ID}.md","w").write(entry)
print("entry written", len(entry), "short_description chars", len(sd))
print("cutouts", cut_names, "figure bytes", fsz, f2sz, f3sz)
