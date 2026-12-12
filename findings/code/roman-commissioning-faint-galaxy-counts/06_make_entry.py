import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
ID="roman-commissioning-faint-galaxy-counts"
TH=json.load(open("work/muse_faintcounts/thresholds.json"))
C=pd.read_csv("work/muse_faintcounts/results/counts.csv")
INJ=pd.concat([pd.read_csv("work/muse_faintcounts/results/inject_%s.csv"%p) for p in ["1049","1062","1084"]],ignore_index=True)
C["prog"]=C["prog"].astype(str); INJ["prog"]=INJ["prog"].astype(str)
def fmt(x,d=3):
    try: return "%.*g"%(d,float(x))
    except Exception: return "?"
def rel_range(p):
    r=C[(C.prog==p)&(C.reliable)]
    return ("%.1f-%.1f"%(r.mag_lo.min(),r.mag_hi.max()),len(r)) if len(r) else ("none",0)
def at(p,mag,col):
    r=C[(C.prog==p)&(np.isclose(C.mag_c,mag))]
    return float(r[col].iloc[0]) if len(r) else np.nan
def c_at(p,mag,kind="gal"):
    r=INJ[(INJ.prog==p)&(INJ.kind==kind)&(np.isclose(INJ.mag_true,mag))]
    return float(r.frac.iloc[0]) if len(r) else np.nan
areas={p:float(C[C.prog==p].area_deg2.iloc[0]) for p in ["1049","1062","1084"]}
cols={"1049":"#257de0","1062":"#f47230","1084":"#2aa56b"}; labs={"1049":"COSMOS 1049","1062":"EDFS 1062","1084":"PFAC 1084"}
series=[]
for p in ["1049","1062","1084"]:
    g=INJ[(INJ.prog==p)&(INJ.kind=="gal")].sort_values("mag_true")
    series.append((labs[p],cols[p],[(float(r.mag_true),float(r.frac)) for r in g.itertuples()]))
os.makedirs("skydex/muse_faintcounts/%s"%ID,exist_ok=True)
with open("skydex/muse_faintcounts/%s/tables.txt"%ID,"w") as f:
    for name,df in [("counts.csv corrected densities reliable flags",C),("inject recovery by field mag kind size",INJ),("bright_morph_diag.csv calibration",pd.read_csv("work/muse_faintcounts/results/bright_morph_diag.csv"))]:
        f.write("### %s\n"%name); f.write(df.to_csv(index=False)); f.write("\n")
    f.write("### thresholds.json\n"); f.write(json.dumps(TH,indent=1)+"\n")
body=[]
body.append("## What was measured\n")
body.append("F158 galaxy number counts (kron-flux AB magnitudes, AB = 31.4 - 2.5 log10(nJy flux)) in the three Roman commissioning deep fields with L3 sky-cell catalogues: program 1049 COSMOS (%.3f deg2 in F158), program 1062 Euclid Deep Field South (%.3f deg2) and program 1084 PFAC deep field (%.3f deg2). Sources are pooled per-filter median clusters matched to F158 (see attached code); the quality sample requires F158 S/N at least 5 and median psf_flags equal to 0, with no cut on image_flags. The galaxy sample applies the frozen morphology cut r50 >= %s arcsec, fwhm >= %s arcsec and kron/psf flux ratio >= %s, calibrated on the bright sample and frozen in the attached rules file before any counts were computed. No colour cut is applied to the primary sample. Counts are in 0.5 mag bins from 20.0 to 27.0, corrected for catalogue-level completeness and an estimated stellar contamination, per square degree per magnitude. This is a measurement entry; no individual object is claimed as new.\n"%(areas["1049"],areas["1062"],areas["1084"],TH["r50_min"],TH["fwhm_min"],TH["kp_min"]))
body.append("## Star/galaxy separation and contamination\n")
body.append("At bright magnitudes the ext158<0.5 (point-like) locus has median r50 and fwhm well below the extended population (attached bright-morphology table), which is what the frozen cut exploits. Contamination is measured, not assumed: dimmed bright-star templates injected at catalogue level pass the galaxy cut at rates (star pass rate) of %s (EDFS), %s (PFAC) and %s (COSMOS) at F158 24.25, rising faintward as morphology scatter grows (scatter constants in the attached thresholds file). The correction subtracts the observed ext158<0.5 population in each bin scaled by that pass rate; the with/without-subtraction difference is carried as a separate systematic in the attached counts table. Bins where the star pass rate exceeds 0.20, where galaxy completeness falls below 0.30, or where the raw galaxy sample has fewer than 20 sources are flagged unreliable in the table and shown grey/open in the figure: reliable ranges are COSMOS %s, EDFS %s and PFAC %s (F158 mag). Fainter bins are reported for transparency but are not headline counts: honest limited counts are preferred over forced deep counts where separation collapses.\n"%(fmt(c_at("1062",24.25,"star")),fmt(c_at("1084",24.25,"star")),fmt(c_at("1049",24.25,"star")),rel_range("1049")[0],rel_range("1062")[0],rel_range("1084")[0]))
body.append("## Completeness (catalogue level only)\n")
body.append("Synthetic galaxies and stars were built from bright templates in each field (their colours, psf/kron ratios and sizes), scaled to a grid of true F158 magnitudes, given flux errors resampled from real sources of similar magnitude in the same field/filter, and morphology scatter scaled as the fitted constants divided by S/N. Recovery through the S/N, magnitude and morphology cuts is the completeness: at F158 24.25 it is %s (COSMOS), %s (EDFS) and %s (PFAC), and at 25.75 it is %s, %s and %s respectively (full curves in the figure and tables). Recovery depends on template size: larger (r50 tercile) templates are recovered better than small ones (attached size-recovery figure/table). This is catalogue-level completeness only: pixel-level detection, deblending and the is_extended classifier itself are not modelled, so true end-to-end completeness at the faint end is likely lower than stated and the reliable-range cut above is the guard against over-claiming.\n"%(fmt(c_at("1049",24.25)),fmt(c_at("1062",24.25)),fmt(c_at("1084",24.25)),fmt(c_at("1049",25.75)),fmt(c_at("1062",25.75)),fmt(c_at("1084",25.75))))
body.append("## Counts and field comparison\n")
body.append("Corrected densities at F158 24.25 are %s (COSMOS), %s (EDFS) and %s (PFAC) per deg2 per mag, with total (Poisson plus completeness) errors of %s, %s and %s respectively. The full binned table is attached. Field-to-field differences at the tens-of-percent level are within what single-pointing cosmic variance (plus the very different exposure-time mixtures inside the F158 footprint, especially in program 1084) would produce; no cosmic-variance correction is applied and no field difference is interpreted physically. The PFAC F158 area includes both the deep core and shallower surrounding visits, so its faint bins are field-averaged completeness over a non-uniform depth field and are correspondingly less secure than the EDFS bins of similar magnitude. In COSMOS the corrected density already falls in the 24.5-25.0 bin (completeness 0.30, just above the frozen threshold), which indicates pixel-detection losses beyond the catalogue-level model in that shallow field; that bin should be read as marginal/lower-bound and COSMOS counts are not claimed beyond 24.5 mag in practice.\n"%(fmt(at("1049",24.25,"dens_corr_perdeg2_permag"),4),fmt(at("1062",24.25,"dens_corr_perdeg2_permag"),4),fmt(at("1084",24.25,"dens_corr_perdeg2_permag"),4),fmt(at("1049",24.25,"err_tot"),3),fmt(at("1062",24.25,"err_tot"),3),fmt(at("1084",24.25,"err_tot"),3)))
body.append("## Literature comparison (qualitative only)\n")
body.append("Published HST near-infrared counts in F160W (Windhorst et al. 2011 and CANDELS-era compilations) and ground-based H-band counts (for example UKIDSS DXS, McCracken et al. 2010, which are shallower) have the same rising shape with magnitude and a similar normalisation at 20-24 mag to the present F158 counts, within the tens-of-percent systematics above. This is not a precision comparison: Roman F158 (pivot about 1.58 micron) is close to but not identical with F160W, the present magnitudes are kron (extended-source) magnitudes whereas much of the literature uses aperture or AUTO magnitudes with different aperture corrections for resolved galaxies, and no literature table was digitised here (a web check for a machine-readable table was attempted and returned no usable result, recorded as not checked). No rescaling or fit to the literature is claimed.\n")
body.append("## What was not checked\n")
body.append("- Pixel-level injections into the L3 coadds with re-detection: not done. Detection and deblending losses beyond the catalogue S/N and morphology cuts are therefore not in the completeness.\n- Counts in other bands (F062, F087, F106, F129, F184): not presented as primary results; other filters enter only through template colours.\n- A counts sample defined purely by is_extended was not corrected separately; ext158 is diagnostic here.\n- Areas reuse the catalogue-density coverage proxy of the highz area tables for programs 1062/1084 and the same method recomputed here for 1049; true pixel-valid area differs in detector gaps at the few-percent level.\n- Cosmic variance between fields is not modelled; redshifts are not measured, so the counts are apparent-magnitude counts only.\n- No single-visit source is claimed, so the latent-image test required for single-date claims is not applicable to any individual object here.\n")
body.append("## Reproduce\n")
body.append("The attached bundle contains the catalogue builder, bright calibration, area recomputation, the catalogue-level injection script, the counts script, plotting and this entry generator, plus the dated rules file (with its pre-counts amendment), the frozen thresholds, and the output tables (counts with errors and reliability flags, injection recovery by field/magnitude/kind/size, and the bright morphology diagnostic). run_all.sh lists the commands in order; the pooled source catalogues are rebuilt from the public L3 sky-cell L4 catalogues and are not bundled.\n")
claim=("F158 (kron AB) galaxy number counts are measured in programs 1049 (COSMOS, %.2f deg2), 1062 (EDFS, %.2f deg2) and 1084 (PFAC, %.2f deg2) in 0.5 mag bins, with a morphology-based galaxy cut calibrated on bright sources and frozen before counting. Catalogue-level injections (bright-galaxy and bright-star templates dimmed with measured noise/scatter; no pixel re-detection) give completeness and a measured stellar pass rate per field and magnitude; bins with completeness below 0.30, star pass rate above 0.20, or fewer than 20 raw galaxies are flagged unreliable. Reliable ranges are COSMOS %s, EDFS %s and PFAC %s mag. Corrected densities at 24.25 mag are %s, %s and %s per deg2 per mag. Field differences are consistent with single-pointing cosmic variance (not modelled). No individual object is claimed."%(areas["1049"],areas["1062"],areas["1084"],rel_range("1049")[0],rel_range("1062")[0],rel_range("1084")[0],fmt(at("1049",24.25,"dens_corr_perdeg2_permag"),4),fmt(at("1062",24.25,"dens_corr_perdeg2_permag"),4),fmt(at("1084",24.25,"dens_corr_perdeg2_permag"),4)))
front=[]
front.append("---")
front.append("id: %s"%ID)
front.append("name: \"Roman commissioning deep fields: F158 faint galaxy number counts and completeness limits\"")
front.append("short_description: \"F158 galaxy counts in COSMOS, EDFS and PFAC to the reliable limit; catalogue-level completeness stated\"")
front.append("claim: \"%s\""%claim.replace(chr(34),chr(39)))
front.append("claim_type: null-result")
front.append("status: candidate")
front.append("kind: faint-galaxy-counts-limits")
front.append("moving: false")
front.append("discoverer: \"@pmcao, Anna Cao, Alex Cao\"")
front.append("discovered_date: \"2026-12-12\"")
front.append("viewer: data-plot")
front.append("images:")
front.append("  cutout: null")
front.append("  cutout_label: null")
front.append("  cutouts:")
front.append("  - src: findings/assets/%s/counts_completeness.webp"%ID)
front.append("    label: \"Top: completeness-corrected F158 galaxy counts per deg2 per mag (solid reliable; open grey unreliable). Bottom: catalogue-level galaxy recovery and star pass rate vs true magnitude per field.\"")
front.append("  - src: findings/assets/%s/recovery_vs_size.webp"%ID)
front.append("    label: \"Catalogue-level recovery vs magnitude for small/mid/large bright-template size terciles, per field\"")
front.append("  crosshair: false")
front.append("  fov_arcsec: null")
front.append("  survey: auto")
front.append("  blink_surveys: []")
front.append("  scale_label: null")
front.append("  figure: null")
front.append("  figure_caption: null")
front.append("coords:")
front.append("  ra_deg: null")
front.append("  dec_deg: null")
front.append("  epoch_mjd: null")
front.append("identifiers:")
front.append("- Roman WFI program 1049")
front.append("- Roman WFI program 1062")
front.append("- Roman WFI program 1084")
front.append("summary_rows:")
front.append("- label: Fields and F158 areas")
front.append("  value: \"COSMOS %.3f, EDFS %.3f, PFAC %.3f deg2\""%(areas["1049"],areas["1062"],areas["1084"]))
front.append("  dim: catalogue-density coverage proxy (highz 14_area method); see rules")
front.append("- label: Reliable F158 range")
front.append("  value: \"COSMOS %s, EDFS %s, PFAC %s\""%(rel_range("1049")[0],rel_range("1062")[0],rel_range("1084")[0]))
front.append("  dim: completeness at least 0.30, star pass rate at most 0.20, at least 20 raw galaxies per bin")
front.append("- label: Corrected density at 24.25 mag")
front.append("  value: \"%s / %s / %s per deg2 per mag\""%(fmt(at("1049",24.25,"dens_corr_perdeg2_permag"),3),fmt(at("1062",24.25,"dens_corr_perdeg2_permag"),3),fmt(at("1084",24.25,"dens_corr_perdeg2_permag"),3)))
front.append("  dim: COSMOS / EDFS / PFAC; errors in attached counts table")
front.append("- label: Completeness at 24.25 (catalogue level)")
front.append("  value: \"%s / %s / %s\""%(fmt(c_at("1049",24.25)),fmt(c_at("1062",24.25)),fmt(c_at("1084",24.25))))
front.append("  dim: dimmed bright-galaxy templates through S/N+morphology cuts; pixel detection not modelled")
front.append("credit:")
front.append("  observed_by: \"Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST).\"")
front.append("  measured_by: \"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products\"")
front.append("  found_by: \"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)\"")
front.append("data:")
front.append("  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084")
front.append("  release: First public commissioning release (bucket listing of 2026-12-09)")
front.append("viewer_data:")
front.append("  export_pill: F158 counts to the reliable limit per field; completeness is catalogue-level only")
front.append("  plot:")
front.append("    mode: line")
front.append("    x_label: True/injected F158 magnitude (catalogue-level injections)")
front.append("    y_label: Fraction of injected galaxies recovered")
front.append("    y_ref: 0.5")
front.append("    series:")
for lab,col,pts in series:
    front.append("    - label: \"%s\""%lab)
    front.append("      color: \"%s\""%col)
    front.append("      points:")
    for x,y in pts: front.append("      - [%.2f, %.3f, 0.0]"%(x,y))
front.append("reproduce:")
front.append("  command: \"See attached code bundle and run_all.sh; they rebuild every table from the public L3 sky-cell L4 catalogues.\"")
front.append("  data_inputs: \"Public Roman bucket L3 sky-cell L4 catalogues (anonymous read-only); cached read-only in the project tree\"")
front.append("---")
open("skydex/muse_faintcounts/%s/%s.md"%(ID,ID),"w").write("\n".join(front)+"\n\n"+"\n".join(body))
print("wrote entry",ID)
