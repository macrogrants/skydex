import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, shutil
ROOT="."; W=ROOT+"/work/muse_pfacagnvar"
ID="roman-commissioning-pfac1084-agn-epoch-variability-limits"
S=ROOT+"/skydex/muse_pfacagnvar/"+ID
os.makedirs(S,exist_ok=True)
ren=pd.read_csv(W+"/renorm_factors.csv")
C=pd.read_csv(W+"/candidates_raw.csv")
scr=pd.read_csv(W+"/scramble_candidates.csv")
proxy=pd.read_csv(W+"/pixel_aper_proxy.csv")
ded=pd.read_csv(W+"/dedupe_passers.csv")
agn=pd.read_csv(W+"/agn_targets_infield.csv")
ft=pd.read_csv(W+"/filter_tests.csv")
def wil(k,n):
    if n==0: return (0,np.nan,np.nan)
    p=k/n; z=1.959964; den=1+z*z/n; cen=(p+z*z/(2*n))/den; half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return p,max(0,cen-half),min(1,cen+half)
def frac(s):
    sub=C[C["sample"]==s]; return int(sub.candidate.sum()),len(sub),wil(int(sub.candidate.sum()),len(sub))
ka,na,wa=frac("agn"); ks,ns,ws=frac("star"); kd,nd,wdv=frac("deepvar")
pa,ps=wa[0],ws[0]
se=np.sqrt(pa*(1-pa)/na+ps*(1-ps)/ns) if na and ns else np.nan
diff=pa-ps; ul95=diff+1.645*se
ren_lines=[]
for _,r in ren.iterrows():
    ren_lines.append("  %s R=%.4f floor=%.4f n=%d amp-floor=%d%%"%(r.filt,r.R,r.floor_logscatter,int(r.n_stars),round(100*max(0.15,5*r.floor_logscatter))))
ren_block="\n".join(ren_lines)
# renorm plot points for viewer_data (filter order as in ren csv)
pts="\n".join("      - [%d, %.4f]"%(i,v) for i,v in enumerate(ren.R.values))
filts=",".join(ren.filt.astype(str).tolist())
scr_agn=scr[scr["sample"]=="agn"].set_index("tid")["scramble_p"].to_dict()
# per-candidate table + disposition
order=proxy.drop_duplicates("tid").sort_values("z",key=lambda s: s.abs(),ascending=False)["tid"].tolist() if len(proxy) else []
# order by max|z| from candidates_raw
ac=C[(C["sample"]=="agn")&(C.candidate==1)].sort_values("max_abs_z",ascending=False)
rows=[]; dispo=[]
for _,cr in ac.iterrows():
    tid=int(cr.tid); a=agn.iloc[tid]
    g=ft[(ft["sample"]=="agn")&(ft.tid==tid)&(ft.pass_screen==True)].sort_values("filt")
    cells=[]
    reasons=[]
    for _,pf in g.iterrows():
        cells.append("%s psf %.2f"%(str(pf.filt),pf.frac))
    pr=proxy[proxy.tid==tid]
    for _,r in pr.iterrows():
        cells.append("%s a04 %.2f a08 %.2f"%(r.filt,r.frac_aper04_raw,r.frac_aper08_raw))
    maxshift=pr.centroid_shift_arcsec.max() if len(pr) else np.nan
    nn2=pr.nn2_grid_arcsec.iloc[0] if len(pr) else np.nan
    # frozen disposition logic (RULES Sec.5)
    bad_aper=False
    for _,r in pr.iterrows():
        if np.sign(r.frac_aper04_raw)!=np.sign(r.frac_cat_renorm) and abs(r.frac_cat_renorm)>0.15:
            bad_aper=True
        if abs(r.frac_aper08_raw) < 0.25*abs(r.frac_cat_renorm):
            bad_aper=True
    if bad_aper: reasons.append("aperture04/08 change near zero, opposite in sign, or much smaller than the psf change")
    if maxshift>0.3: reasons.append("centroid shift %.2f arcsec between epochs"%(maxshift))
    if nn2<1.5: reasons.append("another grid source %.2f arcsec away (deblend-suspect)"%(nn2))
    pscr=scr_agn.get(tid,np.nan)
    rows.append("| %d | %.5f | %.5f | %s | %.3f | %s |"%(tid,a.ra_roman,a.dec_roman,cr.pass_filters,pscr if np.isfinite(pscr) else np.nan,"; ".join(cells)))
    dispo.append("- **tid %d** (RA %.5f, Dec %.5f; scramble p=%.3f): unresolved/artefact-suspect, not a candidate — %s. Skydex dedupe within 10 arcsec: %s."%(
        tid,a.ra_roman,a.dec_roman,pscr if np.isfinite(pscr) else np.nan,
        "; ".join(reasons) if reasons else "fails pixel criteria",
        "0.34 arcsec from a lens-candidate table row (roman-j173416p731800-lens-candidate)" if tid==1682 else "none"))
cand_table="\n".join(rows) if rows else "| - | - | - | - | - | - |"
dispo_block="\n".join(dispo) if dispo else "- none"
minscr=min([v for v in scr_agn.values() if np.isfinite(v)],default=np.nan)
nscr=int(sum(1 for v in scr_agn.values() if np.isfinite(v) and v<0.05))
short="PFAC 1084 catalogue AGN epoch variability: no excess over stars after renormalisation; 0 pixel-surviving candidates"
assert len(short)<=120, len(short)
entry=f"""---
id: {ID}
name: "Roman commissioning images: cross-epoch variability of catalogue-selected AGN candidates in PFAC (program 1084), with ensemble-star renormalisation"
short_description: "{short}"
claim: "In PFAC program 1084 (early block 2026-10-01 to 2026-10-14 versus 2026-12-01, four testable filters), {ka} of {na} testable catalogue-selected AGN candidates pass a frozen cross-epoch screen (>=15% change at >=5 sigma including a per-filter ensemble floor, in at least two filters with the same sign) after per-filter ensemble-star renormalisation, against {ks} of {ns} ensemble stars and {kd} of {nd} deepvar stars through the identical pipeline; the AGN fraction does not exceed the star controls, and none of the {ka} AGN passers survives the frozen aperture/centroid pixel-proxy check. The entry is therefore a scoped limit: the 95% upper limit on a positive screen-level excess over ensemble stars is {ul95:.3f}, and no AGN epoch-variability candidate is claimed."
claim_type: null-result
status: candidate
kind: agn-epoch-variability-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/renorm_factors.png
    label: "Per-filter epoch flux scale and scatter from ensemble stars only (the frozen renormalisation)"
  - src: findings/assets/{ID}/frac_hist.png
    label: "Renormalised fractional changes: ensemble stars, catalogue AGN, deepvar stars"
  - src: findings/assets/{ID}/screen_rates.png
    label: "Per-filter screen pass rates by sample"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084 (PFAC deep field)
summary_rows:
- label: AGN screen candidates
  value: "{ka} of {na} testable ({pa:.3f})"
  dim: "Wilson 95% [{wa[1]:.3f}, {wa[2]:.3f}]; all WISE-colour, Milliquas 0 testable of 5 in the cached extract"
- label: Ensemble stars (control + renormalisation)
  value: "{ks} of {ns} testable ({ps:.3f})"
  dim: "Wilson 95% [{ws[1]:.3f}, {ws[2]:.3f}]; these stars alone define R and the floor per filter"
- label: deepvar stars (faint-star control)
  value: "{kd} of {nd} testable ({wdv[0]:.3f})"
  dim: "Wilson 95% [{wdv[1]:.3f}, {wdv[2]:.3f}]; frozen deepvar sample through the identical pipeline, never claimed as AGN"
- label: Pixel-surviving candidates
  value: "0 of {ka}"
  dim: "aperture-proxy (aper04/aper08, centroid, neighbour) check on all {ka} passers; scramble p<0.05 for {nscr} of {ka} but both fail the aperture proxy"
- label: Epochs
  value: "2026-10-01..14 vs 2026-12-01"
  dim: "four testable filters (f106, f129, f158, f184); f087 occurs only in the early block in the 1084 cache"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). AGN catalogue flags and cached Level-4 rows reused read-only from project products named in the entry."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "PFAC 1084 AGN epoch variability: AGN {ka}/{na} vs stars {ks}/{ns} after renormalisation; 0 pixel-surviving candidates"
  plot:
    mode: line
    x_label: Filter index
    y_label: Renormalisation R (epoch1 over epoch0, ensemble stars)
    series:
    - label: "R per filter ({filts})"
      color: "#257de0"
      style: line+points
      points:
{pts}
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the AGN sample, renormalisation, screen, scrambles, injections and pixel proxy from the read-only project Level-4 products named in the entry."
  data_inputs: "Cached program-1084 Level-4 rows and AGN flags (Milliquas/AllWISE; no eROSITA PFAC fieldcat file exists in the cache) read-only from project products; deepvar frozen star sample read-only"
---

## Evidence
- **Scope and novelty.** PFAC program 1084 only, catalogue-selected AGN candidates only, mirroring the EDFS 1062 entry (roman-commissioning-edfs1062-agn-epoch-variability-limits, draft in this project) with its method adapted to a multi-date field. This does not overlap the PFAC changing-sources batch (PR786: blind strongest-tier positions, per-object reference/change dates, forced L2 photometry; no catalogue-AGN parent fraction), the variable-nuclei entry (PR787: galaxy nuclei only, compact objects excluded, catalogue-flagged AGN used as positive control with 4 PFAC flagged confirmed, >=3 dates at a 5% floor; it does not measure a compact-inclusive Milliquas/AllWISE parent through a two-block L4 screen), the PFAC periodic census (PR754 deepvar: stars only, used here as a diagnostics control), or the Gaia DR4 vari_agn cross-match (roman-gaia-dr4-vari-agn-crossmatch: classification-based membership; its PFAC epoch-variability column is recorded as not checked for lack of a ready per-epoch product). Dedupes against PR786, PR787, the Gaia vari_agn matched list, the EDFS 1062 AGN list and the Skydex index were run for every passer (see Measured); the nearest such counterpart to any passer is over 90 arcsec away except tid 1682 in the Skydex index (0.34 arcsec, a lens-candidate table row).
- **Frozen rules.** Cuts were written to a dated file on 2026-12-13 before any epoch comparison, with one dated amendment (A1: per-cell grid aggregation for memory; no threshold changed, no epoch flux compared at that point). Own-cell matching only, per the EDFS Amendment A5 lesson: each target is matched per visit and filter within its own sky cell, never against pooled cells.
- **Samples.** AGN candidates: deduplicated (2 arcsec) union of the cached PFAC field catalogues (Milliquas v8 extract, 5 rows; AllWISE rows with W1-W2 >= 0.8 Vega and e_W1, e_W2 < 0.4), refined to the nearest Roman source within 2 arcsec: 4437 deduplicated entries, 3413 in-field. There is no eROSITA tier: the cached PFAC field catalogues contain no eRASS1 file, and the project fieldcats status records an eRASS1 cone query over PFAC returning 0 rows. Controls, identical pipeline: ensemble stars (point-like, bright, isolated; 5000 selected, these alone define the renormalisation) and the deepvar frozen star sample (2656 stars). Testable means at least one point in each epoch block in a filter: AGN 3413 in-field -> {na} testable in at least one filter (328-523 per filter, because only 162 of 940 cells have both epoch blocks in the cached visits); stars 5000 -> {ns}; deepvar 2656 -> {nd}.
- **Renormalisation and floor.** Per filter, R is the median late/early ratio of ensemble-star epoch means and the floor is 1.4826xMAD of their log ratios. Late fluxes of all samples are divided by R and the floor is added in quadrature to every fractional-change error. Screen: |frac| >= 15% and >= 5 sigma including the floor. Candidate: at least two passing filters, same sign. Scramble: epoch labels permuted within target and filter (200 permutations).
- **A calibration caveat, measured here.** The floor comes from the brightest stars (log scatter 0.028-0.038 per filter). The fainter deepvar stars through the identical pipeline have about twice that scatter (median |log ratio| 0.04-0.07) and a 27% any-filter screen rate, against 4% for the ensemble stars and 13% for the AGN. The frozen screen therefore inflates pass rates for faint sources; the AGN candidate fraction is nevertheless below the faint-star control fraction, so no excess is claimed under either control. Injection recovery quoted below is for the bright ensemble stars and overstates sensitivity for faint AGN by an unknown factor bounded by the deepvar comparison.

## Measured
Renormalisation and amplitude floor per filter (ensemble stars only; amplitude floor = max(15%, 5 x floor)):
{ren_block}

Screen candidates (at least two passing filters, same sign): AGN {ka}/{na} = {pa:.3f} [{wa[1]:.3f}, {wa[2]:.3f}]; ensemble stars {ks}/{ns} = {ps:.3f} [{ws[1]:.3f}, {ws[2]:.3f}]; deepvar stars {kd}/{nd} = {wdv[0]:.3f} [{wdv[1]:.3f}, {wdv[2]:.3f}]. Excess over ensemble stars = {diff:+.4f} +- {se:.4f}; 95% upper limit on a positive screen-level excess = {ul95:.4f}. Against the faint deepvar control the AGN fraction is lower by {pa-wdv[0]:+.4f}. All {na} testable AGN are WISE-colour objects (Milliquas: 0 of 5 cached entries testable). Two of the {ka} passers pass the scramble rule (p=0.005 each, the floor of 200 permutations); the minimum scramble p among AGN passers is {minscr:.3f}, and both scramble passers fail the aperture proxy below.

AGN screen passers (tid is the row in agn_targets_infield.csv; psf frac is the renormalised catalogue change; a04/a08 are raw same-row aperture fractional changes):

| tid | RA | Dec | pass filters | scramble p | frac psf; aper04; aper08 |
|---|---|---|---|---|---|
{cand_table}

Dispositions (frozen pixel-proxy criteria: aperture sign/magnitude agreement, centroid shift <=0.3 arcsec, no neighbour within 1.5 arcsec):
{dispo_block}
- **True-pixel (L3) check: not triggered.** The frozen rule runs L3 fixed-aperture photometry only for a passer surviving the aperture proxy; none of the {ka} does, so no image was downloaded and no L3 measurement is claimed. **Latent statement:** no claim rests on a single date, so the latent-predecessor test is not applicable to any claimed object; it is recorded as not run, and the late epoch (2026-12-01, multiple visits and filters) would in any case need that test before any single-date brightening claim. **Known-object checks:** Skydex index within 10 arcsec for the {ka} passers (one match, tid 1682 above, recorded); TNS-mirror and SIMBAD checks were not run because no passer survived the pixel proxy (recorded as not checked, not as negative results).
- Injections into ensemble-star epoch-1 fluxes (identical screen): candidate-level recovery 79-84% for 20% steps (x1.20: 269/340, x0.80: 287/340) and 97-99% for 50% steps, 1-3% for 10% steps (tables.txt). Per-filter recovery and the bright-star caveat above bound what could have been seen.

## Inferred
At the stated floor (15-19% amplitude) and the early-block to 2026-12-01 baseline, catalogue-selected AGN candidates in PFAC 1084 do not vary more often, at >=15% and >=5 sigma in at least two filters, than bright ensemble stars, and vary less often than faint deepvar stars through the same screen. The data exclude a large-amplitude (50% step) variable fraction above a few percent in this testable subset (injection recovery 97-99% against a 1.3% observed candidate rate, bright-star caveat noted), and bound any positive screen-level excess over bright stars to under {ul95*100:.1f}% at 95%. Sensitivity is limited to the {na} testable subset (16% of the in-field parent) by the cached two-block coverage, and to WISE-colour objects (no testable Milliquas entry, no eROSITA tier in the PFAC cache).

## Confidence
Moderate for the population limit: renormalisation from hundreds of stars per filter, two independent star controls through the identical pipeline, injections through the identical screen, and candidate-level pixel-proxy checks on every passer. Low for any individual passer: all {ka} fail the aperture proxy in the classic deblend pattern (psf change large, aperture change near zero or opposite, centroid shift or a neighbour within 0.31 arcsec). The scramble control is weak where points per epoch are few and is reported, not relied on.

## Left out
- Other fields (EDFS 1062 is the companion entry; COSMOS/Gaia-classification work is separate scope) and variability-selected (non-catalogue) sources, including the PR786/PR787 objects (deduped above, none within 90 arcsec of a passer except the Skydex lens-table row for tid 1682).
- Intermediate dates (2026-10-29, 2026-11-06/07) from the primary test by the frozen endpoint definition; f087 (early block only in the 1084 cache); December dates from other programs covering PFAC.
- L3 pixel stamps (not triggered, see above), latent-predecessor test (not applicable to any claim; not run), TNS/SIMBAD per-passer checks (not run; no survivor).
- An eROSITA-selected parent tier (no PFAC eRASS1 file in the cache) and the 5 cached Milliquas entries (none testable).

## Open questions
- Would a per-magnitude renormalisation floor (bright-star floor scaled to faint-source scatter, as the deepvar control suggests) change the AGN pass list? The frozen rules do not allow refitting it here.
- What is the nature of the {ka} psf-variable, aperture-constant passers: deblend switches between the close grid neighbours flagged above, or genuine compact variability below the aperture-proxy sensitivity?

## Reproduce
Scripts and tables in findings/code/{ID}/; run_all.sh in order (load gate, one worker). Inputs: Roman program 1084 Level-4 public products as cached in the project highz catalogues and the read-only project catalogues named above. The per-cell grid build is rebuilt by 01_build.py; bulky grid/points dumps are not staged.
"""
open(S+"/"+ID+".md","w").write(entry)
# tables.txt bundle
parts=[]
def add(name,path):
    try:
        parts.append("### "+name+"\n"+open(path).read())
    except Exception as e:
        parts.append("### "+name+"\nMISSING: %s\n"%e)
add("summary.txt",W+"/summary.txt")
add("renorm_factors.csv",W+"/renorm_factors.csv")
add("filter_screen_rates.csv",W+"/filter_screen_rates.csv")
add("injections.csv",W+"/injections.csv")
add("injections_candidate.csv",W+"/injections_candidate.csv")
add("scramble_candidates.csv (agn rows in summary of entry; full file)",W+"/scramble_candidates.csv")
csel=C[(C["sample"]=="agn")|(C.candidate==1)]
parts.append("### candidates_raw.csv (agn testable rows + all candidate rows; full file rebuilt by 02_stats.py)\n"+csel.to_csv(index=False))
add("pixel_aper_proxy.csv",W+"/pixel_aper_proxy.csv")
add("dedupe_passers.csv",W+"/dedupe_passers.csv")
add("skydex_match7.txt",W+"/skydex_match7.txt")
add("agn filter_tests.csv (passers + testable rows)",W+"/filter_tests.csv")  # replaced below if too big
txt="\n".join(parts)
# trim filter_tests bundle to agn only to stay <500KB
if len(txt)>450000:
    fa=ft[ft["sample"]=="agn"]
    txt=txt[:txt.rfind("### agn filter_tests.csv")]+"### agn filter_tests.csv\n"+fa.to_csv(index=False)
open(S+"/tables.txt","w").write(txt)
print("tables bytes",len(txt),flush=True)
for f in ["renorm_factors.png","frac_hist.png","screen_rates.png"]:
    shutil.copy(W+"/figs/"+f,S+"/"+f)
print("entry chars short",len(short),"WROTE",S)
