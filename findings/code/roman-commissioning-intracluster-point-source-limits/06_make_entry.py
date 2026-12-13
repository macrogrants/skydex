import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, json, shutil, numpy as np, pandas as pd
warnings.simplefilter("ignore"); EID="roman-commissioning-intracluster-point-source-limits"
S=pd.read_csv("work/muse_intrastars/results/cluster_summary.csv")
P=pd.read_csv("work/muse_intrastars/results/pooled.csv")
B=pd.read_csv("work/muse_intrastars/results/bright20.csv") if os.path.exists("work/muse_intrastars/results/bright20.csv") else pd.DataFrame()
try: PX=pd.read_csv("work/muse_intrastars/results/pixel_visual.csv")
except Exception: PX=pd.DataFrame()
def f3(x):
    try: return "NA" if pd.isna(x) else f"{float(x):.3f}"
    except Exception: return "NA"
def f1(x):
    try: return "NA" if pd.isna(x) else f"{float(x):.1f}"
    except Exception: return "NA"
pool={r.control:r for r in P.itertuples()}
pa=pool.get("all"); pr=pool.get("rot"); po=pool.get("off")
cand=bool(pa is not None and pa.nsig>=3 and pr.nsig>=2 and po.nsig>=2)
M=S[(S.measured==True)&(S.headline_eligible==True)] if "headline_eligible" in S else S[S.measured==True]
nm=len(M); ntot=len(S)
notmeas="; ".join(S[S.measured==False].cluster_id.astype(str)) or "none"
claim=(f"Point-like (r50158<0.15 arcsec and fwhm158<0.22 arcsec, 20.0<=m158<=24.5, S/N>=5) source surface density in the intracluster zone "
 f"(cluster disc minus red-sequence member-galaxy exclusion discs) of {nm} headline-eligible measured known clusters (13 in program 1049 + 1 in 1062, passing the RULES A2 bright-star scale diagnostic; Abell 3128 and the three 1084 clusters are secondary scale-flagged, per-cluster values in tables; [KLI2012] 631 NOT_MEASURED, coverage 0.79), "
 f"against azimuthal rotations of the member-disc mask and identical-cut offset fields. Pooled excess is {f3(pa.dens)} +- {f3(pa.sig_dens)} per arcmin^2 "
 f"({f1(pa.nsig)} sigma, all controls; rotations {f1(pr.nsig)} sigma; offsets {f1(po.nsig)} sigma), so under the frozen pass rule this is "
 + ("an EXCESS_CANDIDATE requiring the pixel/catalogue checks in the body, not a claim of individual intracluster stars. " if cand else
   f"reported as 95% upper limits (pooled UL95 {f3(pa.UL95)} per arcmin^2), not a detection. ")
 + "This is distinct from the diffuse intracluster-light surface-brightness limits (PR784/PR801, sources masked) and from galaxy luminosity functions (PR874, sample2 counts with no morphology): here only morphologically point-like sources between member galaxies are counted. No new cluster or individual object is claimed.")
lines=[]
lines.append("---"); lines.append("id: "+EID)
lines.append("name: "+json.dumps("Roman commissioning fields: intracluster point-source density limits in known clusters"))
lines.append("short_description: "+json.dumps("Point-like source density between cluster members in 19 known clusters vs rotated/offset controls: limits"))
lines.append("claim: "+json.dumps(claim)); lines.append("claim_type: measurement"); lines.append("status: candidate")
lines.append("kind: intracluster-point-source-density-measurement"); lines.append("moving: false")
lines.append("discoverer: "+json.dumps("@pmcao, Anna Cao, Alex Cao")); lines.append("discovered_date: "+json.dumps("2026-12-13"))
lines.append("viewer: data-plot"); lines.append("images:"); lines.append("  cutout: null"); lines.append("  cutout_label: null"); lines.append("  cutouts:")
for fn,lab in [("forest.webp","Per-cluster intracluster point-like density excess (20.0<=m158<=24.5) with 1-sigma errors; red line and band are the pooled value"),
               ("secondary.webp","Pooled density excess by secondary magnitude bin (same estimator; secondary bins carry no pass test)"),
               ("pixel_montage.webp","F158 L3 coadd cutouts (11 arcsec) of the brightest real-zone point-like sources; red cross is the catalogue position")]:
    lines.append(f"  - src: findings/assets/{EID}/{fn}"); lines.append("    label: "+json.dumps(lab))
lines.append("  crosshair: false"); lines.append("  fov_arcsec: 360"); lines.append("  survey: auto"); lines.append("  blink_surveys: []")
lines.append("  scale_label: 360 arcsec across"); lines.append("  figure: null"); lines.append("  figure_caption: null")
lines.append("coords:"); lines.append("  ra_deg: 52.46083"); lines.append("  dec_deg: -52.58000"); lines.append("  epoch_mjd: null")
lines.append("identifiers:")
for ident in ["Roman WFI program 1049","Roman WFI program 1061","Roman WFI program 1062","Roman WFI program 1084","Abell 3128 (ACO 3128)"]:
    lines.append("- "+ident)
def srow(label,value,dim):
    lines.append("- label: "+label); lines.append("  value: "+json.dumps(value)); lines.append("  dim: "+json.dumps(dim))
lines.append("summary_rows:")
srow("Clusters measured", f"{nm} headline-eligible of {ntot} frozen clusters measured (13x1049 + 1x1062); secondary scale-flagged: Abell 3128 (1061), 3x1084; NOT_MEASURED: {notmeas}", "centres read-only from the audited clusterLF table (Abell at corrected ACO centre 52.46083,-52.58000)")
srow("Pooled point-like density excess (primary 20.0-24.5)", f"{f3(pa.dens)} +- {f3(pa.sig_dens)} per arcmin^2 ({f1(pa.nsig)} sigma all-control; UL95 {f3(pa.UL95)})", "rotations-only and offsets-only significances in the pooled table; pass rule frozen in RULES.md")
srow("Abell 3128", (f"excess density {f3(M[M.cluster_id=='Abell3128'].dens_excess_arcmin2.iloc[0]) if nm and 'Abell3128' in list(M.cluster_id) else 'NOT_MEASURED'} per arcmin^2 in R=600 arcsec zone" ), "1061 morphology built F158-only from read-only catraw tiles on a different fwhm scale (bright-star median 0.54 vs calibrated 0.15-0.18 arcsec): Abell is secondary scale-flagged and excluded from headline pooling per RULES A2; 1084 clusters likewise secondary")
srow("Bright contributors", f"20 brightest real-zone point-like sources tabulated; {int(B.shred_proxy_2arcsec_RS.sum()) if len(B) else 'NA'} within 2 arcsec of a red-sequence sample2 source (shred proxy)", "SIMBAD 2 arcsec cone results and nearest-sample2 separations in tables")
srow("Pixel sample", (f"{len(PX)} sources visually classified: " + ", ".join(f"{k} {v}" for k,v in (PX.visual_class.value_counts().to_dict().items() if len(PX) else [])) if len(PX) else "see pixel_quant.csv"), "F158 L3 coadd cutouts; counts are not rescaled by pixel classes")
lines.append("credit:")
lines.append("  observed_by: "+json.dumps("Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Cluster centres: audited table in work/muse_clusterLF/results/clusters_final.csv (wave-1 SIMBAD-matched peaks; Abell 3128 at the SIMBAD ACO centre)."))
lines.append("  measured_by: "+json.dumps("@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"))
lines.append("  found_by: "+json.dumps("@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"))
lines.append("data:"); lines.append("  survey: "+json.dumps("Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084"))
lines.append("  release: "+json.dumps("First public commissioning release (bucket listing of 2026-12-09)"))
lines.append("viewer_data:"); lines.append("  export_pill: "+json.dumps("Pooled intracluster point-source excess reported as limits (see claim)"))
lines.append("  plot:"); lines.append("    mode: line"); lines.append("    x_label: cluster index (measured, frozen order)"); lines.append("    y_label: density excess per arcmin^2")
lines.append("    y_ref: 0.0"); lines.append("    series:"); lines.append("    - label: \"per-cluster excess density\""); lines.append("      color: \"#b03030\""); lines.append("      points:")
for i,r in enumerate(M.itertuples()):
    lines.append(f"      - [{i}, {float(r.dens_excess_arcmin2):.4f}, {float(r.sig_E_over_A):.4f}]")
lines.append("reproduce:"); lines.append("  command: "+json.dumps("See attached code bundle and run_all.sh; they rebuild every table from the parent catalogues listed in the body and RULES.md."))
lines.append("  data_inputs: "+json.dumps("muse_faintcounts sources_dedup catalogues (1049/1062/1084), muse_clusters catraw F158 tiles (1061, built in-work), muse_clusters sample2 member lists, audited cluster centres from muse_clusterLF."))
lines.append("---"); lines.append("")
lines.append("## What was measured"); lines.append("")
lines.append("Frozen rules (attached RULES.md) were written on 2026-12-13 before any intracluster-zone count was computed. The observable is the surface density of morphologically point-like F158 sources located between cluster member galaxies. Members are sample2 red-sequence galaxies (|C1-C1c|<=0.20) in the zone disc; the intracluster zone is that disc (R=180 arcsec, 600 arcsec for Abell 3128 at z=0.060141) minus member exclusion discs (10/6/4/2.5 arcsec by member magnitude) and minus discs around every other frozen cluster. The point-like sample reuses the frozen muse_starcounts cuts (r50158<0.15 arcsec and fwhm158<0.22 arcsec, S/N>=5, psf_flags==0) in the primary interval 20.0<=m158<=24.5, which lies inside the starcounts reliable ranges for 1049/1062/1084. Program 1061 (Abell 3128) has no faintcounts morphology catalogue, so an F158-only pooled morphology catalogue was built inside this work from the read-only muse_clusters catraw tiles with the same 0.5-arcsec pooling; its reliability range is unmeasured and Abell results carry that caveat. Controls are the seven 45-degree rotations of the member-disc mask about the cluster centre and identical-cut offset fields (300 arcsec, 1200 arcsec for Abell, diagonals in frozen order until two valid). Areas come from a 5-arcsec grid with the clusterLF 30-arcsec nearest-source coverage proxy; zones with coverage <0.80 are NOT_MEASURED. Errors combine Poisson counts with the larger of control-density scatter and Poisson control variance.")
lines.append("")
lines.append("## Novelty boundary"); lines.append("")
lines.append("PR784/PR801 (muse_icl) mask catalogue sources and measure diffuse surface brightness; the lone 490 excess there was assessed as a tile-pedestal systematic in PR801. PR874 (muse_clusterLF) counts sample2 galaxies (red-sequence and all-source, no morphology) as luminosity functions. Neither counts point-like sources between members. A Skydex index check (commit b97fc423ef90, 769 findings) finds no intracluster point-source entry; matches at the frozen centres are recorded in the tables. At cluster redshifts individual red-giant stars are far below detection, so even a positive density excess would denote point-like sources as a class (brightest giants at low redshift, globular/UCD-like compact sources, foreground stars, or artefacts), adjudicated by the pixel and catalogue checks below - not individual intracluster stars.")
lines.append("")
lines.append("## Results"); lines.append("")
per="; ".join([f"{r.cluster_id} {f3(r.dens_excess_arcmin2)}+-{f3(r.sig_E_over_A)} (UL95 {f3(r.UL95_density_arcmin2)})" for r in M.itertuples()])
lines.append(f"Per-cluster primary density excesses (per arcmin^2): {per}. Pooled: all-control {f3(pa.dens)}+-{f3(pa.sig_dens)} ({f1(pa.nsig)} sigma); rotations-only {f1(pr.nsig)} sigma; offsets-only {f1(po.nsig)} sigma. The frozen pass rule requires pooled >=3 sigma with both control sets >=2 sigma and no single cluster contributing over half the pooled excess; the verdict under that rule is stated in the claim. Secondary magnitude bins, control-by-control counts/areas/coverages, member counts, and planted-recovery ratios are in the attached tables. The catalogue-level planted test (seed 20261213, synthetic point positions uniform in each real zone, identical membership/estimator) tests the counting code path only; it is not a detection-completeness measurement. Detection-completeness context is the published muse_starcounts catalogue-level injection result (F158 galaxy-to-star leakage <=0.0055 in its fields), not recomputed here.")
lines.append("")
lines.append("## Bright contributors, catalogue and pixel checks"); lines.append("")
if len(B):
    blines="; ".join([f"{r.cluster_id} m{r.m158:.2f} sep-member {r.sep_nearest_member:.1f}arcsec SIMBAD[{r.simbad_cone2arcsec}]" for r in B.head(8).itertuples()])
else: blines="see bright20.csv in tables"
lines.append(f"The 20 brightest real-zone point-like sources are tabulated (bright20.csv) with nearest-member and nearest-sample2 separations and a dated SIMBAD 2-arcsec cone check: {blines}. Sources within 2 arcsec of a red-sequence sample2 galaxy are flagged as a shredding proxy in the table; they remain in the counts (no post-hoc removal was frozen). Pixel cutouts for the brightest 12 (20 if an excess candidate had passed) are in the montage and pixel_quant.csv, with visual classes in pixel_visual.csv; counts are not rescaled by pixel classes (muse_starcounts amendment A3 showed the pooled star sample carries a single-visit artefact component that must not be subtracted post hoc). The latent/persistence predecessor test does not apply: densities rest on pooled multi-visit L3 catalogues and no individual faint source is claimed.")
lines.append("")
lines.append("## Limits and systematics"); lines.append("")
lines.append("- Morphology: r50/fwhm point-like cuts at faint magnitudes admit compact galaxies and artefacts; the pixel sample bounds, but does not subtract, that contamination. Galaxy-to-star leakage from the parent starcounts injections is <=0.0055 in F158 fields.")
lines.append("- Membership/zone: radius plus red-sequence slice only; projected clusters and field galaxies inside member discs are excluded by construction, but foreground/background point-like sources cancel only in expectation against the controls.")
lines.append("- Depth steps: mosaic depth steps between a zone and its rotations/offsets are the known failure mode in these fields (clusterLF); rotation controls share the same disc footprint and mitigate, but do not eliminate, this systematic.")
lines.append("- Program 1061: no starcounts reliability range exists; the primary interval is applied unchanged and Abell densities should be read with that caveat. No completeness correction is applied anywhere; densities are as-catalogued in the frozen interval.")
lines.append("")
lines.append("## Checks not done"); lines.append("")
lines.append("Pixel-level injection completeness was not done (catalogue-level planted test only, as frozen). Gaia cross-matching of individual contributors was not done (SIMBAD cones and sample2 neighbours only). Spectroscopic membership was not available. The live Skydex validator was not run by the agent; the offline validator result is recorded in the work tables. No individual-object claim is made anywhere in this entry.")
lines.append("")
outdir="skydex/muse_intrastars/"+EID; os.makedirs(outdir,exist_ok=True)
open(outdir+"/"+EID+".md","w").write("\n".join(lines)+"\n")
for fn in ["forest","secondary"]:
    shutil.copy(f"work/muse_intrastars/figs/{fn}.webp",outdir+f"/{fn}.webp")
mp="work/muse_intrastars/figs/pixel_montage.png"
if os.path.exists(mp):
    from PIL import Image
    im=Image.open(mp).convert("RGB"); im.thumbnail((950,950)); im.save(outdir+"/pixel_montage.webp",quality=62)
parts=[]
for fn in ["clusters_frozen.csv","cluster_summary.csv","pooled.csv","controls.csv","secondary_bins.csv","bright20.csv","pixel_quant.csv","pixel_visual.csv","skydex_matches.txt"]:
    p=f"work/muse_intrastars/results/{fn}"
    if os.path.exists(p): parts.append("### "+fn+"\n"+open(p).read())
open("work/muse_intrastars/results/tables.txt","w").write("\n".join(parts))
open("work/muse_intrastars/results/entry_id.txt","w").write(EID+"\n")
print("entry",EID,"cand",cand,"tables",os.path.getsize("work/muse_intrastars/results/tables.txt"),flush=True)
