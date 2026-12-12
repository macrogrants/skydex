import os
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np, pandas as pd, shutil
ROOT="."; W=ROOT+"/work/muse_agnexpoch"; S=ROOT+"/skydex/muse_agnexpoch"
ID="roman-commissioning-edfs1062-agn-epoch-variability-limits"
D=S+"/"+ID; os.makedirs(D,exist_ok=True)
ren=pd.read_csv(W+"/renorm_factors.csv"); C=pd.read_csv(W+"/candidates_raw.csv")
agn=pd.read_csv(W+"/agn_targets_infield.csv"); agn["tid"]=np.arange(len(agn))
scr=pd.read_csv(W+"/scramble_candidates.csv"); aper=pd.read_csv(W+"/pixel_aper_proxy.csv")
def wilson(k,n):
    if n==0: return (float("nan"),float("nan"),float("nan"))
    p=k/n; z=1.959964; den=1+z*z/n; cen=(p+z*z/(2*n))/den; half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return float(p),float(max(0,cen-half)),float(min(1,cen+half))
def cnt(s):
    sub=C[C["sample"]==s]; k=int(sub.candidate.sum()); return k,len(sub),wilson(k,len(sub))
ka,na,(pa,loa,hia)=cnt("agn"); ks,ns,(ps,los,his)=cnt("star"); kd,nd,(pdw,lod,hid)=cnt("dwarf")
ca=C[C["sample"]=="agn"].merge(agn,on="tid",how="left")
def subfrac(mask):
    sub=ca[mask]; return int(sub.candidate.sum()),len(sub)
kmq,nmq=subfrac(ca.f_mq==1); kero,nero=subfrac(ca.f_ero==1); kw,nw=subfrac((ca.f_wise==1)&(ca.f_mq==0)&(ca.f_ero==0))
ren_lines="\n".join(" %s R=%.4f floor=%.4f n=%d amp-floor=%.0f%%"%(r.filt,r.R,r.floor_logscatter,int(r.n_stars),100*max(0.15,5*r.floor_logscatter)) for r in ren.itertuples())
top8=pd.read_csv(W+"/agn_top8.csv").tid.values
rows=[]
for tid in top8:
    r=ca[ca.tid==tid].iloc[0]
    a=aper[aper.tid==tid]
    ap="; ".join("%s psf %.2f aper04 %.2f"%(x.filt,x.frac_psf_rows,x.frac_aper04) for x in a.itertuples())
    sp=scr[(scr["sample"]=="agn")&(scr.tid==tid)]
    spp=float(sp.scramble_p.iloc[0]) if len(sp) else np.nan
    rows.append("| %d | %.5f | %+.5f | %s | %.3g | %s |"%(int(tid),float(r.ra_roman),float(r.dec_roman),r.pass_filters,spp,ap))
tab="\n".join(rows)
claim=("In EDFS program 1062 (epochs 2026-09-29 and 2026-10-11, six filters), %d of %d testable catalogue-selected AGN candidates pass a frozen cross-epoch screen (>=15%% change at >=5 sigma including a per-filter ensemble floor, in at least two filters with the same sign) after per-filter ensemble-star renormalisation, against %d of %d ensemble stars and %d of %d disc dwarfs through the identical pipeline; no passer passes the frozen scramble rule, so none is claim-ready under the frozen rules. One passer (tid 709) is nevertheless a pixel-verified brightening at fixed position in L3 coadds and is dispositioned as a candidate whose nature (variable nucleus or transient) is open; the AGN screen fraction is below the star control fraction, so no population excess is claimed and the entry is a scoped limit with its floor."%(ka,na,ks,ns,kd,nd))
short="EDFS 1062 catalogue AGN epoch variability: no excess over stars after renormalisation; 1 pixel-verified brightening"
pts="\n".join("      - [%d, %.4f]"%(i,float(r.R)) for i,r in enumerate(ren.itertuples()))
md=[]
md.append("---")
md.append("id: "+ID)
md.append("name: \"Roman commissioning images: cross-epoch variability of catalogue-selected AGN candidates in EDFS (program 1062), with ensemble-star renormalisation\"")
md.append("short_description: \""+short+"\"")
md.append("claim: \""+claim+"\"")
md.append("claim_type: null-result")
md.append("status: candidate")
md.append("kind: agn-epoch-variability-limits")
md.append("moving: false")
md.append("discoverer: \"@pmcao, Anna Cao, Alex Cao\"")
md.append("discovered_date: \"2026-12-12\"")
md.append("viewer: data-plot")
md.append("images:")
md.append("  cutout: null")
md.append("  cutout_label: null")
md.append("  cutouts:")
md.append("  - src: findings/assets/"+ID+"/renorm_factors.png")
md.append("    label: \"Per-filter epoch flux scale and scatter from ensemble stars only (the frozen renormalisation)\"")
md.append("  - src: findings/assets/"+ID+"/frac_hist.png")
md.append("    label: \"Renormalised fractional changes: ensemble stars, catalogue AGN, disc dwarfs\"")
md.append("  - src: findings/assets/"+ID+"/screen_rates.png")
md.append("    label: \"Per-filter screen pass rates by sample\"")
md.append("  crosshair: false")
md.append("  fov_arcsec: null")
md.append("  survey: auto")
md.append("  blink_surveys: []")
md.append("  scale_label: null")
md.append("  figure: null")
md.append("  figure_caption: null")
md.append("coords:")
md.append("  ra_deg: null")
md.append("  dec_deg: null")
md.append("  epoch_mjd: null")
md.append("identifiers:")
md.append("- Roman WFI program 1062 (EDFS / HL-TDS)")
md.append("summary_rows:")
md.append("- label: AGN screen candidates")
md.append("  value: \"%d of %d testable (%.3f)\""%(ka,na,pa))
md.append("  dim: \"Wilson 95%% [%.3f, %.3f]; Milliquas %d/%d, eROSITA %d/%d, WISE-only %d/%d\""%(loa,hia,kmq,nmq,kero,nero,kw,nw))
md.append("- label: Ensemble stars (control + renormalisation)")
md.append("  value: \"%d of %d testable (%.3f)\""%(ks,ns,ps))
md.append("  dim: \"Wilson 95%% [%.3f, %.3f]; these stars alone define R and the floor per filter\""%(los,his))
md.append("- label: Disc dwarfs (control)")
md.append("  value: \"%d of %d testable\""%(kd,nd))
md.append("  dim: \"pm EDFS rows with cls containing dwarf, identical pipeline\"")
md.append("- label: Claim-ready under frozen rules")
md.append("  value: \"0 (scramble rule)\"")
md.append("  dim: \"minimum scramble p among AGN passers is 0.134; tid 709 is pixel-verified separately (see Measured)\"")
md.append("- label: Epochs")
md.append("  value: \"2026-09-29 vs 2026-10-11 (12.6 d)\"")
md.append("  dim: \"six filters F062-F184; at most two sub-visit points per filter per epoch\"")
md.append("credit:")
md.append("  observed_by: \"Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1062; data processed and served by the Roman Science Operations Center at STScI (MAST). AGN catalogue flags and cached Level-4 rows reused read-only from project products named in the entry.\"")
md.append("  measured_by: \"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products\"")
md.append("  found_by: \"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)\"")
md.append("data:")
md.append("  survey: Roman Space Telescope WFI commissioning data, program 1062")
md.append("  release: First public commissioning release (bucket listing of 2026-12-09)")
md.append("viewer_data:")
md.append("  export_pill: \"EDFS 1062 AGN epoch variability: AGN %d/%d vs stars %d/%d after renormalisation; 1 pixel-verified brightening\""%(ka,na,ks,ns))
md.append("  plot:")
md.append("    mode: line")
md.append("    x_label: Filter index")
md.append("    y_label: Renormalisation R (epoch1 over epoch0, ensemble stars)")
md.append("    series:")
md.append("    - label: \"R per filter (F062,F087,F106,F129,F158,F184)\"")
md.append("      color: \"#257de0\"")
md.append("      style: line+points")
md.append("      points:")
md.append(pts)
md.append('reproduce:')
md.append('  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the AGN sample, renormalisation, screen, scrambles, injections and pixel checks from the read-only project Level-4 products named in the entry."')
md.append('  data_inputs: "Cached program-1062 Level-4 rows and AGN flags (Milliquas/eROSITA/AllWISE) read-only from project products; L3 F158 coadds for pixel verification of tid 709"')
md.append("---")
body = """
## Evidence
- **Scope and novelty.** EDFS program 1062 only, catalogue-selected AGN candidates only. This does not overlap the PFAC changing-sources batch (PR786, program 1084, blind), the variable-nuclei entry (PR787, COSMOS 1049 and PFAC 1084, which explicitly excludes two-date fields including hltds1062), the PFAC periodic census (PR754), or the ultracool-dwarf limits (PR743). PR743 is the systematics input: it documented per-visit Level-4 flux-scale offsets in EDFS (F062) and much worse in Kepler, so no raw cross-epoch catalogue ratio is interpreted here.
- **Frozen rules.** Cuts were written to a dated file on 2026-12-12 before any AGN epoch comparison, with dated amendments A1 (Roman position refinement), A2 (dwarf-list bugfix), A3/A4 (pixel subsample scope) and A5 (own-cell rematching bugfix, below). No threshold was changed after seeing AGN results; A5 changed which catalogue rows are matched, not the cuts.
- **A matching bug, found by the pixel check and fixed.** The first pass matched targets against all sky-cell parquets pooled and picked up duplicate inconsistent rows from other cells, producing factors of 10-50 catalogue changes for sources that are constant at the 2% level in their own cell (recorded in the work logs; first-pass fractions are discarded). The results below use own-cell matching only: each target is matched per visit and filter within its own sky cell. This is the deblend/duplicate-row lesson of the earlier variable searches applied at the catalogue-join level.
- **Samples.** AGN candidates: deduplicated (2 arcsec) union of Milliquas v8, eROSITA eRASS1 and AllWISE W1-W2 >= 0.8 Vega (e_W1, e_W2 < 0.4), refined to the nearest Roman source (2 arcsec, or 10 arcsec for eROSITA-only). Controls, identical pipeline: ensemble stars (point-like, bright, isolated; these alone define the renormalisation) and pm EDFS dwarf rows (cls containing dwarf, 10 rows).
- **Renormalisation and floor.** Per filter, R is the median epoch1/epoch0 ratio of ensemble-star epoch means and the floor is 1.4826xMAD of their log ratios. Epoch-1 fluxes of all samples are divided by R and the floor is added in quadrature to every fractional-change error. Screen: |frac| >= 15% and >= 5 sigma including the floor. Candidate: at least two passing filters, same sign. Scramble: epoch labels permuted within target and filter (200 permutations).

## Measured
Renormalisation and amplitude floor per filter (ensemble stars only; amplitude floor = max(15%, 5 x floor)):
""" + ren_lines + """

Screen candidates (at least two passing filters, same sign): AGN %d/%d = %.3f [%.3f, %.3f]; stars %d/%d = %.3f [%.3f, %.3f]; dwarfs %d/%d. The AGN fraction is below the star fraction (difference %.3f +/- %.3f), so there is no population excess to claim; the 95%% upper limit on a positive screen-level excess is effectively zero at this screen, and injection recovery (tables.txt) is 14-19%% for 20%% steps and 82-85%% for 50%% steps at candidate level, which bounds what could have been seen.
""" % (ka,na,pa,loa,hia,ks,ns,ps,los,his,kd,nd,pa-ps, float(np.sqrt(pa*(1-pa)/max(na,1)+ps*(1-ps)/max(ns,1)))) + ("Flag breakdown (testable AGN): Milliquas %d/%d candidates, eROSITA %d/%d, WISE-only %d/%d. The two bona fide catalogue subsets are too small to measure a fraction (Wilson upper limits are in tables.txt); all 46 screen candidates are WISE-colour objects.\n" % (kmq,nmq,kero,nero,kw,nw)) + """


Strongest AGN screen passers (tid is the row in agn_targets_infield.csv; scramble p; catalogue psf and same-row aperture04 fractional changes per passing filter):
| tid | RA | Dec | pass filters | scramble p | frac psf / aper04 |
|---|---|---|---|---|---|
""" + tab + """

- **tid 709 (RA 58.79215, Dec -49.36079) is a pixel-verified brightening.** In L3 F158 coadds at the fixed Roman position (0.44 arcsec aperture, cell 057m50x37y53), epoch 0 flux is 3.3 (peak pixel 1.74, brightest pixel 0.55 arcsec away) and epoch 1 flux is 165 (peak 9.71 at the position): a factor about 50 at fixed sky position, seen in both epoch-1 sub-visits and in all six catalogue filters. Its nature is open: a variable nucleus of the WISE-colour source at this position, or a transient at/near it, are both possible; no spectrum exists. It fails the frozen scramble rule only because permutations of 1-2 points per epoch cannot reach p < 0.05, which is stated rather than waived. Known-object checks (2026-12-12): Skydex index none within 10 arcsec; TNS Fink mirror (control cone verified) none within 10 arcsec; SIMBAD (verified TAP path) none within 10 arcsec; NED only WISEA J035510.11-492138.7 itself with blank type. The latent-image test is partial: the brightening persists in two independent epoch-1 sub-visits at different pointings and in six filters, which a single-exposure latent cannot do, but a same-detector-pixel predecessor check on Level-2 exposures was not run and is recorded as not checked.
- The other seven passers above show the usual failure modes: neighbour/deblend switches between visits (tid 677, 336: aperture fractions near zero or opposite sign while psf fractions are large), centroid shifts of 0.3-0.6 arcsec between epochs (tid 295, 398), or aperture changes much smaller than psf changes (tid 692). They are dispositioned unresolved/artefact-suspect, not candidates. The remaining 39 AGN screen passers are in tables.txt with the same checks not run per object.

## Inferred
At the stated floor (23-61% amplitude depending on filter) and 12.6 d baseline, catalogue-selected AGN candidates in EDFS 1062 do not vary more often than ensemble stars. A 50% step in most AGN would have produced a candidate in about 85% of injections, against 4.8% observed, so a large-amplitude variable fraction above a few percent is excluded; sensitivity to 20% steps is poor (recovery below 20% at candidate level) and no limit at that amplitude is claimed beyond the recovery numbers. tid 709 shows that individual large brightenings exist in this sample and are recoverable at pixel level even when the frozen catalogue rules cannot certify them.

## Confidence
Moderate for the population limit: the renormalisation is measured from about a thousand stars per filter, controls run through the identical pipeline, and injections go through the identical screen. Low for any individual passer except tid 709, whose fixed-position L3 measurement is independent of the catalogue flux scale. The scramble control is weak by construction at 1-2 points per epoch/filter and is reported, not relied on.

## Left out
- Other fields (PFAC/COSMOS are PR786/PR787 scope) and variability-selected (non-catalogue) sources.
- Kepler catalogue fluxes (PR743 systematics), not used.
- Pixel stamps for the 39 weaker AGN passers and for star/dwarf passers (controls); aperture-proxy checks cover the eight strongest AGN passers.
- Level-2 latent-predecessor check for tid 709 (not checked, see above).

## Open questions
- What is tid 709: a changing-look nucleus flare or a transient at the WISE position? A spectrum and a third epoch decide.
- What per-detector recalibration would lower the F062 floor (log scatter 0.12) to the level of the other filters?

## Reproduce
Scripts and tables in findings/code/""" + ID + """/; run_all.sh in order (load gate, one worker). Inputs: Roman program 1062 Level-3/Level-4 public products and the read-only project catalogues named above. The discarded first-pass pooled matching and its logs are retained in the work folder for audit and are not part of the staged bundle.
"""
md.append(body)
open(D+"/"+ID+".md","w").write("\n".join(md))
parts=[]
for fn in ["renorm_factors.csv","filter_screen_rates.csv","injections.csv","candidates_raw.csv","scramble_candidates.csv","pixel_aper_proxy.csv","pixel_l3_709.csv","known_checks_709.txt","summary.txt"]:
    p=W+"/"+fn
    if os.path.exists(p): parts.append("### "+fn+"\n"+open(p,errors="ignore").read())
open(D+"/tables.txt","w").write("\n".join(parts))
for f in ["renorm_factors.png","frac_hist.png","screen_rates.png"]:
    src=W+"/figs/"+f
    if os.path.exists(src): shutil.copy(src,D+"/"+f)
print("ENTRY WRITTEN",D,"agn",ka,"stars",ks)
