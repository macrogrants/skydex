import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
# Generate the Skydex draft entry + bundled tables from results/*.csv.
# All numbers are read from the result tables (no hand-typed densities
# except where a value is selected by a stated rule below).
ID="roman-commissioning-milky-way-star-counts"
OUT=f"skydex/muse_starcounts/{ID}"; os.makedirs(OUT,exist_ok=True)
C=pd.read_csv("work/muse_starcounts/results/counts_all.csv",dtype={"prog":str})
S=pd.read_csv("work/muse_starcounts/results/model_slopes.csv",dtype={"prog":str})
R=pd.read_csv("work/muse_starcounts/results/ratios_vs1062.csv",dtype={"prog":str})
def dens(prog,mc):
    r=C[(C.prog==prog)&(np.isclose(C.mag_c,mc))]
    return float(r.dens_corr_perdeg2_permag.iloc[0]) if len(r) and bool(r.reliable.iloc[0]) else np.nan
def slope(prog):
    r=S[S.prog==prog].iloc[0]; return float(r.slope_log10dens_per_mag),float(r.slope_err),float(r.chi2),int(r.dof)
def relrange(prog):
    r=C[(C.prog==prog)&C.reliable]; return float(r.mag_lo.min()),float(r.mag_hi.max())
# pixel summaries
def pix_summary():
    try: P=pd.read_csv("work/muse_starcounts/results/pixel_quant.csv",dtype={"prog":str})
    except Exception: return "Pixel spot-checks not run."
    lines=[]
    for (p,lo,hi),g in P.groupby(["prog","bin_lo","bin_hi"]):
        n=len(g); nfail=int((g.verdict_quant=="FAIL-ARTEFACT").sum()); namb=int((g.verdict_quant=="AMBIGUOUS").sum()); nren=int((g.verdict_quant=="RENDER_FAIL").sum()); npass=int((g.verdict_quant=="PASS").sum())
        lines.append(f"{p} {lo:.1f}-{hi:.1f}: PASS {npass}/{n}, FAIL-ARTEFACT {nfail}, AMBIGUOUS {namb}, RENDER_FAIL {nren}")
    try: V=pd.read_csv("work/muse_starcounts/results/pixel_visual.csv",dtype={"prog":str})
    except Exception: V=None
    if V is not None and len(V):
        for (p,lo),g in V.groupby(["prog","bin_lo"]):
            lines.append(f"visual {p} {lo:.1f}: artefact {int((g.visual=='artefact').sum())}/{len(g)}, star-like {int((g.visual=='star-like').sum())}, ambiguous/other {int((~g.visual.isin(['artefact','star-like'])).sum())}")
    return "; ".join(lines)
def pix1087_summary():
    try: P=pd.read_csv("work/muse_starcounts/results/pixel1087_quant.csv",dtype={"prog":str})
    except Exception: return "1087 pixel check not run."
    if "verdict_quant" not in P.columns: return "1087 pixel check: no source group found (see tables)."
    n=len(P); return (f"1087 faintest reliable bin (24.0-24.5): {int((P.verdict_quant=='PASS').sum())}/{n} PASS, "
                      f"{int((P.verdict_quant=='FAIL-ARTEFACT').sum())} FAIL-ARTEFACT, exposure {P.exp.iloc[0] if n else '?'}, detector {int(P.det.iloc[0]) if n else '?'}")
# figures to webp
try:
    from PIL import Image
    for name in ["star_counts","ratios_vs1062","pixel_montage","pixel1087_montage"]:
        src=f"work/muse_starcounts/figs/{name}.png"
        if os.path.exists(src):
            im=Image.open(src).convert("RGB")
            # enforce <=150KB figure limit: shrink until under it
            for w,q in [(None,82),(1600,75),(1200,70),(900,65),(700,60)]:
                im2=im.copy()
                if w and im2.width>w: im2=im2.resize((w,int(im2.height*w/im2.width)))
                im2.save(f"{OUT}/{name}.webp",quality=q,method=4)
                if os.path.getsize(f"{OUT}/{name}.webp")<=145000: break
            print(name,"webp bytes",os.path.getsize(f"{OUT}/{name}.webp"),flush=True)
except Exception as e: print("webp conversion failed",e,flush=True)
# tables bundle
parts=[]
def add(name,df):
    parts.append(f"### {name}\n"+df.to_csv(index=False))
add("counts_all.csv (per field/bin: raw, solved corrected via 2-class system, errors; reliable flag frozen in RULES.md)",
    C[["prog","band","mag_lo","mag_hi","mag_c","area_deg2","n_quality","n_star_raw","n_gal_raw","n_neither","Css","Css_err","Lgs","Lsg","Cgg","det","N_star_true","dens_raw_perdeg2_permag","dens_corr_perdeg2_permag","dens_corr_nosub","err_tot","err_pois","err_contam_sys","frac_extlt05_in_star","reliable"]].round(6))
for p in ["1049","1062","1084","1087"]:
    inj=pd.read_csv(f"work/muse_starcounts/results/inject_{p}.csv",dtype={"prog":str})
    add(f"inject_{p}.csv (catalogue-level; kind x cut pass fractions by true mag)",inj)
add("model_slopes.csv (descriptive per-field log-density slope over reliable bins; chi2 shows curvature)",S.round(6))
add("ratios_vs1062.csv (corrected density ratios at common reliable bins)",R.round(6) if len(R) else R)
try:
    col=pd.read_csv("work/muse_starcounts/results/counts_colour.csv",dtype={"prog":str})
    add("counts_colour.csv (colour-binned star counts; indicative correction = mag-bin factor)",col.round(6))
except Exception as e: parts.append(f"### counts_colour missing: {e}")
try:
    mf=pd.read_csv("work/muse_starcounts/results/counts_multifilter_raw.csv",dtype={"prog":str})
    ms=pd.read_csv("work/muse_starcounts/results/multifilter_summary.csv",dtype={"prog":str})
    add("multifilter_summary.csv",ms); add("counts_multifilter_raw.csv (raw only, no correction outside primary band)",mf.round(6))
except Exception as e: parts.append(f"### multifilter missing: {e}")
for fn in ["pixel_quant.csv","pixel1087_quant.csv","bright_diag_f158.csv","bright_diag_1087.csv","area_1087.csv"]:
    try: add(fn,pd.read_csv(f"work/muse_starcounts/results/{fn}",dtype={"prog":str}))
    except Exception: pass
try: add("pixel_visual.csv (visual classification after viewing montage)",pd.read_csv("work/muse_starcounts/results/pixel_visual.csv",dtype={"prog":str}))
except Exception: pass
open(f"{OUT}/tables.txt","w").write("\n".join(parts))
print("tables.txt bytes",os.path.getsize(f"{OUT}/tables.txt"),flush=True)
# viewer data: Css series
def series(prog,color):
    inj=pd.read_csv(f"work/muse_starcounts/results/inject_{prog}.csv",dtype={"prog":str})
    s=inj[(inj.kind=="star")&(inj.cut=="star")].sort_values("mag_true")
    pts="\n      ".join(f"- [{r.mag_true:.2f}, {r.frac:.3f}, 0.0]" for r in s.itertuples())
    lab={"1049":"COSMOS 1049 F158","1062":"EDFS 1062 F158","1084":"PFAC 1084 F158","1087":"Kepler 1087 F146"}[prog]
    return f'    - label: "{lab}"\n      color: "{color}"\n      points:\n      {pts}'
viewer_series="\n".join(series(p,c) for p,c in [("1049","#257de0"),("1062","#f47230"),("1084","#2aa56b"),("1087","#8e44ad")])
# figures list (only existing)
figs=[]
labs={"star_counts":"Top: completeness- and leakage-corrected star densities per deg2 per mag (solid reliable; open unreliable). Bottom: catalogue-level star recovery Css and galaxy-to-star leakage Lgs vs true magnitude.",
      "ratios_vs1062":"Corrected star-density ratios vs EDFS 1062 at common reliable magnitude bins (note the strong magnitude dependence; no single field ratio exists)",
      "pixel_montage":"Faintest-reliable-bin pixel spot-checks in F158 fields (deepest F158 visit per cell; red cross = catalogue position)",
      "pixel1087_montage":"Kepler 1087 faintest-reliable-bin pixel spot-checks (single L2 exposure-detector; red cross = catalogue position)"}
for name in labs:
    if os.path.exists(f"{OUT}/{name}.webp"):
        figs.append(f'  - src: findings/assets/{ID}/{name}.webp\n    label: "{labs[name]}"')
figs_txt="\n".join(figs) if figs else "  - src: null\n    label: null"
s1049=slope("1049"); s1062=slope("1062"); s1084=slope("1084"); s1087=slope("1087")
claim=(f"Milky Way star number counts are measured from point-like (star-sample) sources in Roman commissioning fields 1049 COSMOS (b=+42.2 deg, F158, 0.794 deg2), "
 f"1062 EDFS (b=-48.5 deg, F158, 0.730 deg2), 1084 PFAC (b=+31.3 deg, F158, 2.069 deg2) and 1087 Kepler (b=+13.6 deg, F146 single exposures, coverage-weighted 264.7 deg2 summed footprint over a 145.5 deg2 union). "
 f"The star sample (r50<0.15 arcsec and fwhm<0.22 arcsec in F158; fwhm<0.3785 in 1087) is the complement morphology of the faint-galaxy-counts sample, frozen before counting, with catalogue-level injections only (no pixel re-detection) giving star completeness Css and galaxy-to-star leakage Lgs per field and magnitude; a two-class linear system removes leakage. "
 f"Reliable ranges (Css>=0.30, Lgs<=0.20, at least 20 raw stars, positive solution): COSMOS 17.5-24.5, EDFS 17.5-26.5, PFAC 18.0-26.5, Kepler 21.0-24.5 mag (1087 bright bins solve negative and are excluded; see limits). "
 f"Corrected densities at 23.25 mag are {dens('1049',23.25):.3e} (1049), {dens('1062',23.25):.3e} (1062), {dens('1084',23.25):.3e} (1084) and {dens('1087',23.25):.3e} (1087 F146) per deg2 per mag. "
 f"Descriptive log-density slopes over the reliable ranges are {s1049[0]:.3f}, {s1062[0]:.3f}, {s1084[0]:.3f} and {s1087[0]:.3f} per mag (1049/1062/1084/1087) with very large chi2 (curvature; not a halo-law fit). "
 f"Field ratios vs 1062 vary strongly with magnitude (see ratios table), so no single ratio and no joint halo density law is claimed. "
 f"IMPORTANT LIMIT: pixel spot-checks at the faintest reliable bins show a large artefact component in the pooled star sample (visual artefact 26/48 stamps, star-like 10/48, ambiguous 8/48, no-data 4/48; bright m20.5-21 positive control passes only 0-1/12 with the same recipe, which does centre persistent sources in control stamps), consistent with single-visit catalogue artefacts absent from coadd stacks. Densities are therefore catalogue-level star-candidate counts including artefacts at the per-bin measured rates (tables), with no post-hoc artefact rescaling. Per-bin pixel results: {pix_summary()} {pix1087_summary()}. No individual object is claimed.")
md=f"""---
id: {ID}
name: "Roman commissioning deep fields: Milky Way star counts in COSMOS, EDFS, PFAC and Kepler fields"
short_description: "F158/F146 star counts in COSMOS, EDFS, PFAC and Kepler fields with catalogue-level completeness"
claim: "{claim}"
claim_type: null-result
status: candidate
kind: star-counts-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
{figs_txt}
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
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
- Roman WFI program 1087
summary_rows:
- label: Fields, bands, areas
  value: "1049 F158 0.794, 1062 F158 0.730, 1084 F158 2.069 deg2; 1087 F146 coverage-weighted 264.7 deg2 summed (145.5 union)"
  dim: F158 coverage-proxy areas (highz/faintcounts documented); 1087 per-exposure footprints
- label: Reliable magnitude ranges
  value: "1049 17.5-24.5, 1062 17.5-26.5, 1084 18.0-26.5, 1087 21.0-24.5"
  dim: Css>=0.30, galaxy leakage Lgs<=0.20, >=20 raw stars, positive solved count
- label: Corrected density at 23.25 mag (per deg2 per mag)
  value: "{dens('1049',23.25):.3e} / {dens('1062',23.25):.3e} / {dens('1084',23.25):.3e} / {dens('1087',23.25):.3e}"
  dim: COSMOS / EDFS / PFAC (F158) / Kepler (F146, coverage-weighted); errors in tables
- label: Descriptive slopes (log10 density per mag)
  value: "{s1049[0]:.3f} / {s1062[0]:.3f} / {s1084[0]:.3f} / {s1087[0]:.3f}"
  dim: 1049/1062/1084/1087 over reliable bins; chi2 huge (curvature), not a halo fit; Euclidean reference 0.6
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062, 1084 and 1087; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084, 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Star counts to the reliable limit per field; completeness is catalogue-level only
  plot:
    mode: line
    x_label: True/injected magnitude (catalogue-level injections)
    y_label: Fraction of injected stars recovered in star sample
    y_ref: 0.5
    series:
{viewer_series}
reproduce:
  command: "See attached code bundle and run_all.sh; they rebuild every table from the public catalogues (F158 pools reused read-only from the faint-galaxy-counts work; 1087 per-exposure L4 catalogues)."
  data_inputs: "Public Roman bucket L3 sky-cell L4 catalogues and program 1087 per-exposure L4 catalogues (anonymous read-only); cached read-only in the project tree"
---
"""
open(f"{OUT}/{ID}.md","w").write(md)
print("wrote",f"{OUT}/{ID}.md","short_description chars",len("F158/F146 star counts in COSMOS, EDFS, PFAC and Kepler fields with catalogue-level completeness"),flush=True)
print("claim chars",len(claim),flush=True)
